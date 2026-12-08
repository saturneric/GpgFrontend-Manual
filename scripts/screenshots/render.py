"""Runs the GpgFrontend screenshot mode in an isolated throwaway environment.

Both the render (`--screenshot <scenario>`) and the environment probe
(`--screenshot-env`) are built from the same resolved manifest entry and run
with the same subprocess environment, so their env records are comparable.

The runner itself (command line, environment, work root, exit codes, record
checks, mock key server) is GpgFrontend's scripts/shot/shotrun.py, loaded
from the clone the pipeline reads (common.load_shot_library). This module
adds what only the manual needs: the manifest entry, the footprint check
against the real app data, and the env hash.
"""

from __future__ import annotations

import argparse
import contextlib
import os
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Iterator, Optional

import envhash
import fonts
import gitutil
from common import (DEFAULT_CACHE, DEFAULT_MANIFEST, PipelineError, UsageError, canonical_json,
                    load_json, load_shot_library, split_ids)
from manifest import Entry, Manifest, load_manifest

APPDATA_ROOTS_ENV = "GF_SHOTS_APPDATA_ROOTS"
# The title bar each manifest platform names (the binary's --caption).
CAPTIONS = {"windows11": "windows11"}


def real_appdata_roots() -> list[Path]:
    """Where a real (non-ephemeral) GpgFrontend profile would write."""
    override = os.environ.get(APPDATA_ROOTS_ENV)
    if override is not None:
        return [Path(p) for p in override.split(os.pathsep) if p]
    if os.name == "nt":
        return [Path(os.environ[v]) / "BKTUS" for v in ("LOCALAPPDATA", "APPDATA") if os.environ.get(v)]
    home = Path.home()
    return [
        Path(os.environ.get("XDG_DATA_HOME") or home / ".local" / "share") / "BKTUS",
        Path(os.environ.get("XDG_CONFIG_HOME") or home / ".config") / "BKTUS",
        Path(os.environ.get("XDG_STATE_HOME") or home / ".local" / "state") / "BKTUS",
        Path(os.environ.get("XDG_CACHE_HOME") or home / ".cache") / "BKTUS",
        home / "Library" / "Application Support" / "BKTUS",
    ]


def footprint_snapshot(roots: list[Path]) -> set[str]:
    """Every path under <root>/GpgFrontend* for each root."""
    seen: set[str] = set()
    for root in roots:
        if not root.is_dir():
            continue
        for child in root.iterdir():
            if not child.name.startswith("GpgFrontend"):
                continue
            seen.add(str(child))
            if child.is_dir():
                for dirpath, dirnames, filenames in os.walk(child):
                    for name in dirnames + filenames:
                        seen.add(os.path.join(dirpath, name))
    return seen


@contextlib.contextmanager
def _usage_errors() -> Iterator[None]:
    """The shared runner's usage errors as this pipeline's."""
    import shotrun

    try:
        yield
    except shotrun.UsageError as exc:
        raise UsageError(str(exc)) from exc


@dataclass
class EnvInfo:
    record: dict[str, Any]
    core_hash: str
    env_hash: str
    platform: str
    font_files: list[dict[str, Any]]

    def lock_env(self) -> dict[str, Any]:
        env = envhash.strip_volatile(self.record)
        env["platform"] = self.platform
        env["font_files"] = self.font_files
        return env


@dataclass
class RunOutcome:
    ok: bool
    exit_code: Optional[int]
    reason: str = ""
    detail: str = ""
    env: Optional[EnvInfo] = None
    png: Optional[Path] = None
    json_path: Optional[Path] = None
    geometry: Optional[dict[str, Any]] = None
    footprint: list[str] = field(default_factory=list)

    @property
    def failure(self) -> str:
        return f"{self.reason}: {self.detail}" if self.detail else self.reason


@dataclass
class RenderConfig:
    binary: Path
    gpgfrontend: Path
    work_root: Optional[Path] = None
    keep_work: bool = False
    xvfb_cmd: Optional[list[str]] = None
    appdata_roots: Optional[list[Path]] = None
    font_resolver: fonts.FontResolver = fonts.resolve_font_file


class Renderer:
    def __init__(self, cfg: RenderConfig) -> None:
        self.cfg = cfg
        load_shot_library(cfg.gpgfrontend)
        import shotrun

        with _usage_errors():
            self.runner = shotrun.Runner(Path(cfg.binary), Path(cfg.gpgfrontend), cfg.work_root,
                                         cfg.xvfb_cmd, cfg.keep_work)
        self.binary = self.runner.binary
        self.work_root = self.runner.work_root
        self.xvfb = self.runner.xvfb
        self._font_cache: dict[str, dict] = {}
        self._probe_cache: dict[tuple, RunOutcome] = {}

    def close(self) -> None:
        self.runner.close()

    # Pieces of the shared runner, named as before --------------------------

    def _new_workdir(self) -> Path:
        with _usage_errors():
            return self.runner.new_workdir()

    def subprocess_env(self, work: Path) -> dict[str, str]:
        with _usage_errors():
            return self.runner.subprocess_env(work)

    def request(self, entry: Entry, probe: bool):
        import shotrun

        return shotrun.Request(
            scenario=None if probe else (entry.scenario or ""),
            locale=entry.locale,
            theme=entry.theme,
            fonts=tuple(entry.fonts),
            clock=entry.clock,
            timeout_ms=entry.timeout_ms,
            size=entry.size_str if entry.size is not None else None,
            caption=CAPTIONS.get(entry.platform),
        )

    def command(self, entry: Entry, out: Path, probe: bool) -> list[str]:
        return self.runner.command(self.request(entry, probe), out)

    def list_scenarios(self) -> dict[str, dict[str, str]]:
        import shotrun

        try:
            return self.runner.list_scenarios()
        except shotrun.UsageError as exc:
            raise PipelineError(str(exc)) from exc

    # Running -----------------------------------------------------------------

    def _run(self, entry: Entry, probe: bool, dest_dir: Optional[Path], stem: str) -> RunOutcome:
        roots = self.cfg.appdata_roots if self.cfg.appdata_roots is not None else real_appdata_roots()
        before = footprint_snapshot(roots)
        with _usage_errors():
            attempt = self.runner.run(self.request(entry, probe), dest_dir, stem)
        if attempt.launch_error:
            return RunOutcome(False, None, "launch-failed", attempt.launch_error)
        new = sorted(footprint_snapshot(roots) - before)
        outcome = self._evaluate(entry, probe, attempt)
        outcome.footprint = new
        if new and outcome.ok:
            outcome.ok = False
            outcome.reason = "footprint"
            outcome.detail = "new files outside the throwaway directory: " + ", ".join(new[:10])
        outcome.png = attempt.png
        outcome.json_path = attempt.json
        return outcome

    def _evaluate(self, entry: Entry, probe: bool, attempt) -> RunOutcome:
        import shotrun

        code, record = attempt.code, attempt.record
        if attempt.record_error:
            return RunOutcome(False, code, "invalid-json", attempt.record_error)
        if code != 0:
            reason, detail = shotrun.failure_of(code, attempt.stderr, record, probe)
            return RunOutcome(False, code, reason, detail)
        if record is None:
            return RunOutcome(False, code, "no-json", f"{stem_of(entry, probe)}.json was not written")
        env_record = shotrun.env_of(record) if probe else record.get("env")
        if not isinstance(env_record, dict):
            return RunOutcome(False, code, "no-env", "the record carries no env")
        try:
            env = self.env_info(env_record)
        except PipelineError as exc:
            return RunOutcome(False, code, "env-invalid", str(exc))
        if env_record.get("gate_failures"):
            return RunOutcome(False, code, "environment-gate", ",".join(map(str, env_record["gate_failures"])), env)
        if probe:
            return RunOutcome(True, code, env=env, geometry=None)
        if attempt.png is None:
            return RunOutcome(False, code, "geometry", f"{stem_of(entry, probe)}.png was not written", env)
        problem = check_geometry(record, attempt.png, entry.size)
        if problem:
            return RunOutcome(False, code, "geometry", problem, env)
        return RunOutcome(True, code, env=env, geometry=record)

    def env_info(self, record: dict[str, Any]) -> EnvInfo:
        if record.get("schema") != envhash.ENV_SCHEMA:
            raise PipelineError(f"unsupported env schema {record.get('schema')!r}")
        core = envhash.env_hash_core(record)
        if record.get("env_hash_core") != core:
            raise PipelineError(
                f"env_hash_core cross-check failed: binary says {record.get('env_hash_core')}, "
                f"recomputed {core}")
        files = fonts.font_files(envhash.font_file_list(record), self.cfg.font_resolver, self._font_cache)
        platform = envhash.platform_tag(record, under_xvfb=bool(self.xvfb))
        return EnvInfo(record, core, envhash.final_env_hash(core, platform, files), platform, files)

    def probe(self, entry: Entry) -> RunOutcome:
        key = entry.probe_key()
        if key not in self._probe_cache:
            self._probe_cache[key] = self._run(entry, probe=True, dest_dir=None, stem="env")
        return self._probe_cache[key]

    def render(self, entry: Entry, dest_dir: Path) -> RunOutcome:
        return self._run(entry, probe=False, dest_dir=dest_dir, stem=entry.id)


def stem_of(entry: Entry, probe: bool) -> str:
    return "env" if probe else entry.id


def check_geometry(geometry: dict[str, Any], png: Path,
                   size: Optional[tuple[int, int]] = None) -> str:
    """Whether a render record is well formed and matches its PNG
    (shotrun.check_geometry)."""
    import shotrun

    return shotrun.check_geometry(geometry, png, size)


def comparable_json(path: Path) -> bytes:
    """A render JSON without the fields that legitimately differ per run."""
    data = load_json(path)
    env = data.get("env") if isinstance(data, dict) else None
    if isinstance(env, dict):
        data["env"] = envhash.strip_volatile(env)
    return canonical_json(data)


def freshness_warnings(binary: Path, gpgfrontend: Path, source_paths: list[str]) -> list[str]:
    """A heuristic, not proof that the binary matches the source."""
    warnings: list[str] = []
    binary = Path(binary)
    for candidate in (binary.parent / "BUILD-INFO.json", binary.parent.parent / "BUILD-INFO.json"):
        if candidate.exists():
            info = load_json(candidate, {}) or {}
            head = gitutil.head(gpgfrontend)
            if info.get("commit") and info.get("commit") != head:
                warnings.append(f"{candidate}: commit {info.get('commit')} differs from GpgFrontend HEAD {head}")
            return warnings
    try:
        bin_mtime = binary.stat().st_mtime
    except OSError:
        return warnings
    newest: tuple[float, str] = (0.0, "")
    for rel in source_paths:
        path = Path(gpgfrontend) / rel
        files = [path] if path.is_file() else (p for p in path.rglob("*") if p.is_file()) if path.is_dir() else []
        for f in files:
            m = f.stat().st_mtime
            if m > newest[0]:
                newest = (m, str(f))
    if newest[0] > bin_mtime:
        warnings.append(f"binary {binary} is older than {newest[1]}; it may not contain the latest source")
    return warnings


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Render or probe manifest entries (debug helper).")
    parser.add_argument("--gpgfrontend", required=True, type=Path)
    parser.add_argument("--binary", type=Path, default=os.environ.get("GF_SCREENSHOT_BINARY"))
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST)
    parser.add_argument("--only", required=True, help="comma separated entry ids")
    parser.add_argument("--probe", action="store_true", help="run --screenshot-env instead")
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_CACHE / "render")
    parser.add_argument("--work-root", type=Path)
    parser.add_argument("--keep-work", action="store_true")
    args = parser.parse_args(argv)
    try:
        if not args.binary:
            raise UsageError("--binary or GF_SCREENSHOT_BINARY is required")
        manifest: Manifest = load_manifest(args.manifest)
        by_id = manifest.by_id()
        renderer = Renderer(RenderConfig(args.binary, args.gpgfrontend, args.work_root, args.keep_work))
        rc = 0
        for entry_id in split_ids(args.only):
            if entry_id not in by_id or not by_id[entry_id].renderable:
                raise UsageError(f"unknown or non-renderable id: {entry_id}")
            entry = by_id[entry_id]
            outcome = renderer.probe(entry) if args.probe else renderer.render(entry, args.out_dir)
            if outcome.ok and outcome.env:
                print(f"{entry_id}: ok platform={outcome.env.platform} env_hash={outcome.env.env_hash}"
                      + (f" png={outcome.png}" if outcome.png else ""))
            else:
                rc = 1
                print(f"{entry_id}: failed:{outcome.failure}")
        return rc
    except UsageError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    except PipelineError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
