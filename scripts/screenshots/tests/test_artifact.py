"""run.py --from-renders: images taken from a CI render set (artifact.py)."""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

from helpers import World, write  # noqa: I001 (puts the pipeline on sys.path)

import gitutil
from manifest import load_manifest
from render import CAPTIONS, RenderConfig, Renderer


class ArtifactWorld(World):
    def make_set(self, size: str = "", fonts: str = "Noto Sans", fail: tuple[str, ...] = (),
                 commit: str = "") -> Path:
        """A render_set output directory rendered by the fake binary."""
        out = self.tmp / "set"
        shutil.rmtree(out, True)
        raw = out / "manual" / "raw"
        renderer = Renderer(RenderConfig(self.binary, self.gf, self.work_root))
        self.addCleanup(renderer.close)
        entries = {e.scenario: e for e in load_manifest(self.manifest).entries if e.renderable}
        results: list[dict[str, Any]] = []
        env = None
        for scenario, entry in entries.items():
            request = renderer.request(entry, probe=False)
            if size:
                request = request.__class__(**{**request.__dict__, "size": size})
            attempt = renderer.runner.run(request, raw, scenario)
            ok = scenario not in fail
            files = {"raw": {"path": f"manual/raw/{scenario}.png"},
                     "geometry": {"path": f"manual/raw/{scenario}.json"}}
            results.append({"id": scenario, "set": "manual", "stem": scenario, "scenario": scenario,
                            "theme": "light", "size": None, "ok": ok,
                            "reason": "" if ok else "timeout", "detail": "",
                            "files": files if ok else {}})
            env = attempt.record["env"]
        report = {"schema": 2, "platform": "windows", "caption": CAPTIONS["windows11"], "fonts": fonts,
                  "clock": entry.clock, "locale": entry.locale, "binary": "GpgFrontend.exe",
                  "commit": commit or gitutil.head(self.gf), "env": env, "error": None,
                  "results": results}
        write(out / "report.json", json.dumps(report))
        return out

    def run_import(self, renders: Path, *args: str) -> tuple[int, str, str]:
        return self.run_pipeline("--from-renders", str(renders), *args, binary=False)


class ImportTest(ArtifactWorld):
    def test_import_uploads_and_locks_the_ci_commit(self) -> None:
        renders = self.make_set()
        self.start_cdn()
        code, out, err = self.run_import(renders, "--upload")
        self.assertEqual(code, 0, out + err)
        self.assertEqual(set(self.statuses().values()), {"updated"})
        lock = self.read_lock()
        self.assertEqual({r["gpgfrontend_commit"] for r in lock.values()}, {gitutil.head(self.gf)})
        fonts = lock["a-main"]["env"]["font_files"]
        self.assertTrue(fonts and all(f["sha256"] is None and f["source"] == "ci" for f in fonts))
        self.assertEqual(lock["a-main"]["env"]["platform"], "windows11")
        self.assertIn(b"https://", self.doc("a.md"))

    def test_dirty_tree_does_not_block_an_import(self) -> None:
        renders = self.make_set()
        write(self.gf / "src" / "ui" / "main" / "x.cpp", "dirty\n")
        code, out, err = self.run_import(renders)
        self.assertEqual(code, 0, out + err)
        self.assertEqual(self.statuses()["a-main"], "would-replace")

    def test_another_size_is_not_in_the_artifact(self) -> None:
        renders = self.make_set(size="200x120")
        code, out, _ = self.run_import(renders)
        self.assertEqual(code, 1)
        self.assertEqual(set(self.statuses().values()), {"failed:not-in-artifact"})
        self.assertIn("size-mismatch", out)

    def test_another_font_is_not_in_the_artifact(self) -> None:
        renders = self.make_set(fonts="system")
        code, _, _ = self.run_import(renders)
        self.assertEqual(code, 1)
        self.assertEqual(set(self.statuses().values()), {"failed:env-probe"})

    def test_a_failed_ci_render_fails_only_its_entries(self) -> None:
        renders = self.make_set(fail=("key-generate-dialog",))
        code, _, _ = self.run_import(renders)
        self.assertEqual(code, 1)
        self.assertEqual(self.statuses()["a-dialog"], "failed:not-in-artifact")
        self.assertEqual(self.statuses()["a-main"], "would-replace")

    def test_flags_that_need_a_binary_are_refused(self) -> None:
        renders = self.make_set()
        self.assertEqual(self.run_pipeline("--from-renders", str(renders))[0], 2)  # with --binary
        self.assertEqual(self.run_import(renders, "--repeat", "2")[0], 2)

    def test_a_stopped_run_is_refused(self) -> None:
        renders = self.make_set()
        report = json.loads((renders / "report.json").read_text())
        report["error"] = {"stage": "probe", "reason": "environment-gate"}
        write(renders / "report.json", json.dumps(report))
        self.assertEqual(self.run_import(renders)[0], 2)
