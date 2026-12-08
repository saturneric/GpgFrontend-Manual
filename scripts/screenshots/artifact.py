"""Reads a CI render set instead of running a screenshot-mode binary.

GpgFrontend's render-screenshots workflow renders the manual set on each
platform with scripts/ci/shot/render_set.py and uploads it as an artifact
(screenshots-<platform>). Extracted, it holds report.json (schema 2) and
manual/raw/<scenario>.{png,json}. ArtifactRenderer serves those renders to
run.py and check.py through the same calls as render.Renderer, so the
post-processing, diff, upload and apply steps stay the same.

The render's look (theme, locale, clock, fonts, title bar, size) must be the
entry's; an entry asking for another look fails as not-in-artifact. The font
files were on the CI runner, so their hashes are unknown here: each font
record carries sha256 null and source "ci".
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

import envhash
from common import PipelineError, UsageError, load_shot_library
from manifest import Entry
from render import CAPTIONS, EnvInfo, RunOutcome, check_geometry

REPORT_SCHEMA = 2


def _failed(reason: str, detail: str) -> RunOutcome:
    return RunOutcome(False, None, reason, detail)


class ArtifactRenderer:
    """The renders of one extracted render_set output directory."""

    # No binary: run.py skips the freshness check, which compares one.
    binary = None

    def __init__(self, directory: Path, gpgfrontend: Path) -> None:
        load_shot_library(gpgfrontend)
        self.directory = Path(directory)
        path = self.directory / "report.json"
        try:
            self.report = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            raise UsageError(f"--from-renders: cannot read {path}: {exc}") from exc
        if self.report.get("schema") != REPORT_SCHEMA:
            raise UsageError(f"--from-renders: unsupported report schema {self.report.get('schema')!r}")
        if self.report.get("error"):
            raise UsageError(f"--from-renders: the render run stopped: {self.report['error']}")
        self.commit = str(self.report.get("commit") or "")
        if not self.commit:
            raise UsageError("--from-renders: the report names no build commit")
        self.fonts = tuple(f.strip() for f in str(self.report.get("fonts") or "").split(",") if f.strip())
        self.results = {r["scenario"]: r for r in self.report.get("results") or []
                        if r.get("set") == "manual"}

    def close(self) -> None:
        pass

    # The Renderer interface -------------------------------------------------

    def list_scenarios(self) -> dict[str, dict[str, str]]:
        """Every scenario the set rendered, failed ones included: a failed
        render is reported per entry, not as an unknown scenario."""
        return {name: {"size": r.get("size") or "auto"} for name, r in self.results.items()}

    def probe(self, entry: Entry) -> RunOutcome:
        mismatch = self._look_mismatch(entry)
        if mismatch:
            return _failed("not-in-artifact", mismatch)
        env = self.report.get("env")
        if not isinstance(env, dict):
            return _failed("no-env", "the report carries no environment record")
        return self._with_env(RunOutcome(True, 0), env)

    def render(self, entry: Entry, dest_dir: Path) -> RunOutcome:
        mismatch = self._look_mismatch(entry)
        if mismatch:
            return _failed("not-in-artifact", mismatch)
        result = self.results.get(entry.scenario or "")
        if result is None:
            return _failed("not-in-artifact", f"no manual render of {entry.scenario}")
        if not result.get("ok"):
            return _failed("not-in-artifact",
                           f"the CI render failed: {result.get('reason')}: {result.get('detail', '')[:200]}")
        files = result.get("files") or {}
        try:
            png_src = self.directory / files["raw"]["path"]
            json_src = self.directory / files["geometry"]["path"]
            record = json.loads(json_src.read_text(encoding="utf-8"))
        except (KeyError, TypeError, OSError, ValueError) as exc:
            return _failed("invalid-json", f"{entry.scenario}: {exc}")
        problem = check_geometry(record, png_src, entry.size)
        if problem:
            reason = "not-in-artifact" if problem.startswith("size-mismatch") else "geometry"
            return _failed(reason, problem)
        dest_dir.mkdir(parents=True, exist_ok=True)
        png = dest_dir / f"{entry.id}.png"
        json_path = dest_dir / f"{entry.id}.json"
        shutil.copyfile(png_src, png)
        shutil.copyfile(json_src, json_path)
        env = record.get("env")
        if not isinstance(env, dict):
            return _failed("no-env", "the render record carries no env")
        outcome = RunOutcome(True, 0, png=png, json_path=json_path, geometry=record)
        return self._with_env(outcome, env)

    # Pieces -----------------------------------------------------------------

    def _look_mismatch(self, entry: Entry) -> str:
        """Why @p entry's look is not the one the set was rendered in."""
        wanted = {
            "theme": (entry.theme, "light"),
            "locale": (entry.locale, self.report.get("locale")),
            "clock": (entry.clock, self.report.get("clock")),
            "fonts": (tuple(entry.fonts), self.fonts),
            "caption": (CAPTIONS.get(entry.platform), self.report.get("caption")),
        }
        return ", ".join(f"{key} {mine!r} is not the set's {theirs!r}"
                         for key, (mine, theirs) in wanted.items() if mine != theirs)

    def _with_env(self, outcome: RunOutcome, record: dict[str, Any]) -> RunOutcome:
        try:
            outcome.env = self.env_info(record)
        except PipelineError as exc:
            return _failed("env-invalid", str(exc))
        if record.get("gate_failures"):
            return RunOutcome(False, outcome.exit_code, "environment-gate",
                              ",".join(map(str, record["gate_failures"])), outcome.env)
        return outcome

    def env_info(self, record: dict[str, Any]) -> EnvInfo:
        if record.get("schema") != envhash.ENV_SCHEMA:
            raise PipelineError(f"unsupported env schema {record.get('schema')!r}")
        core = envhash.env_hash_core(record)
        if record.get("env_hash_core") != core:
            raise PipelineError(
                f"env_hash_core cross-check failed: binary says {record.get('env_hash_core')}, "
                f"recomputed {core}")
        files = [{"family": family, "file": None, "sha256": None, "source": "ci"}
                 for family in envhash.font_file_list(record)]
        platform = envhash.platform_tag(record, under_xvfb=False)
        return EnvInfo(record, core, envhash.final_env_hash(core, platform, files), platform, files)
