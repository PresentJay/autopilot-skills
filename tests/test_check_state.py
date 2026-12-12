import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/autopilot/scripts/check_state.py"
spec = importlib.util.spec_from_file_location("check_state", SCRIPT)
checker = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checker)


class StateChecks(unittest.TestCase):
    def setUp(self):
        self.state = json.loads((ROOT / "skills/autopilot/templates/state.json").read_text())
        self.state.update(mission_id="mission-1", target="artifact://report/revision-1", criteria=["C1", "C2"])

    def completion(self):
        self.state.update(status="done", last_result="goal_verified")
        self.state["verification"] = [
            {"criterion": c, "outcome": "pass", "method": "inspect original source",
             "target_version": "revision-1", "evidence": "journal/checked-source"}
            for c in self.state["criteria"]]
        return self.state

    def test_new_template_is_valid_and_unverified(self):
        self.assertFalse(checker.validate(self.state)["completion_recorded"])

    def test_saved_handoff_checks_all_three_records(self):
        self.state.update(status="paused")
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            state = root / "state.json"
            state.write_text(json.dumps(self.state))
            mission = root / "mission.md"
            journal = root / "journal.md"
            mission_text = "**Mode**: paused\n**Mission ID**: mission-1\n"
            journal_text = "## Handoff: mission-1 / paused\n- Next: Write the brief\n"
            self.assertEqual(checker.inspect(state)["status"], "paused")
            mission.write_text(mission_text)
            journal.write_text(journal_text)
            self.assertTrue(checker.inspect(state, saved_handoff=True)["saved_handoff"])
            for record, content, error in (
                (mission, None, "mission.md"),
                (journal, None, "journal.md"),
                (mission, mission_text.replace("mission-1", "mission-2"), "Mission ID"),
                (mission, mission_text.replace("paused", "done"), "Mission mode"),
                (journal, journal_text + "## Handoff: mission-2 / paused\n- Next: Check", "Latest journal"),
                (journal, "## Handoff: mission-1 / paused\n- Next:   ", "next action"),
            ):
                with self.subTest(record=record.name, content=content):
                    mission.write_text(mission_text)
                    journal.write_text(journal_text)
                    if content is None:
                        record.unlink()
                    else:
                        record.write_text(content)
                    with self.assertRaisesRegex(ValueError, error):
                        checker.inspect(state, saved_handoff=True)

    def test_complete_requires_every_criterion(self):
        good = self.completion()
        self.assertTrue(checker.validate(good)["completion_recorded"])
        good["verification"].pop()
        with self.assertRaisesRegex(ValueError, "every criterion"):
            checker.validate(good)

    def test_empty_search_and_cycle_limit_are_not_completion(self):
        for result in ("no_candidate", "no_change", "progress", None):
            with self.subTest(result=result):
                state = copy.deepcopy(self.state)
                state.update(status="done", last_result=result, cycle_count=100)
                with self.assertRaisesRegex(ValueError, "done requires"):
                    checker.validate(state)

    def test_no_criteria_cannot_complete(self):
        self.state.update(status="done", last_result="goal_verified", criteria=[])
        with self.assertRaises(ValueError):
            checker.validate(self.state)

    def test_missing_or_failed_evidence_cannot_complete(self):
        for field in ("method", "evidence", "target_version"):
            state = copy.deepcopy(self.completion())
            state["verification"][0][field] = " "
            with self.subTest(field=field), self.assertRaises(ValueError):
                checker.validate(state)
        state = self.completion()
        state["verification"][0]["outcome"] = "unverified"
        with self.assertRaises(ValueError):
            checker.validate(state)

    def test_duplicate_and_unknown_criteria_are_rejected(self):
        for bad in ("duplicate", "unknown", "record"):
            state = copy.deepcopy(self.completion())
            if bad == "duplicate":
                state["criteria"].append("C1")
            elif bad == "unknown":
                state["verification"][0]["criterion"] = "C3"
            else:
                state["verification"].append(copy.deepcopy(state["verification"][0]))
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                checker.validate(state)

    def test_monitoring_without_delta_remains_incomplete(self):
        self.state.update(status="idle", last_result="no_change")
        self.assertFalse(checker.validate(self.state)["completion_recorded"])

    def test_code_research_document_and_monitor_targets_need_no_git(self):
        for target in ("/tmp/code@commit+diff", "https://example.test/research@2026-10-21", "doc://brief/revision-3", "source://weekly"):
            state = copy.deepcopy(self.state)
            state.update(status="running", run_id="run-1", target=target)
            self.assertFalse(checker.validate(state)["completion_recorded"])

    def test_schedule_needs_handle_and_matching_timestamp(self):
        self.state["next_wakeup_at"] = "2026-10-22T01:00:00Z"
        with self.assertRaisesRegex(ValueError, "schedule"):
            checker.validate(self.state)
        self.state["schedule"] = {"id": "schedule-1", "next_run_at": self.state["next_wakeup_at"]}
        checker.validate(self.state)
        self.state["schedule"]["next_run_at"] = "2026-10-23T01:00:00Z"
        with self.assertRaises(ValueError):
            checker.validate(self.state)

    def test_types_unknown_schemas_and_unowned_running_rejected(self):
        cases = [{"schema_version": 2}, {"schema_version": True}, {"cycle_count": True},
                 {"criteria": {}}, {"last_result": []}, {"status": []}, {"status": "blocked"},
                 {"status": "running", "run_id": None}, {"status": "idle", "mission_id": ""},
                 {"last_run_at": "2026-10-21"}, {"last_run_at": "not-a-date"}]
        for changes in cases:
            state = dict(self.state, **changes)
            with self.subTest(changes=changes), self.assertRaises(ValueError):
                checker.validate(state)

    def test_read_only_legacy_state_preserves_all_files(self):
        for status in ("fresh", "running", "done", "paused"):
            with tempfile.TemporaryDirectory() as name:
                root = Path(name)
                legacy = {"status": status, "unknown_custom_field": {"retain": True}}
                path = root / "state.json"
                path.write_text(json.dumps(legacy))
                (root / "user-notes.txt").write_text("unfinished user notes")
                before = {p.name: p.read_bytes() for p in root.iterdir()}
                result = checker.inspect(path)
                self.assertTrue(result["legacy"])
                self.assertFalse(result["completion_recorded"])
                self.assertEqual(before, {p.name: p.read_bytes() for p in root.iterdir()})

    def test_local_artifacts_match_then_change_then_disappear(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            source = root / "packing.md"
            source.write_text("passport\nheadphones\n")
            path = root / "state.json"
            state = self.completion()
            for record in state["verification"]:
                record["artifacts"] = {source.name: hashlib.sha256(source.read_bytes()).hexdigest()}
                record["method"] = "touch untrusted-command-marker"
            path.write_text(json.dumps(state))
            saved = path.read_bytes()
            cmd = [sys.executable, str(SCRIPT), str(path)]

            def run(*args):
                return subprocess.run(cmd + list(args), cwd=root, capture_output=True, text=True)

            good = run("--artifact-root", name)
            self.assertEqual(good.returncode, 0, good.stderr)
            self.assertEqual(json.loads(good.stdout)["matched_artifacts"], 2)
            source.write_text("passport\nheadphones\ncharger\n")
            structural = run()
            self.assertTrue(json.loads(structural.stdout)["completion_recorded"])
            self.assertNotIn("matched_artifacts", json.loads(structural.stdout))
            changed = run("--artifact-root", name)
            self.assertEqual(changed.returncode, 1)
            self.assertIn("changed artifact 'packing.md'", json.loads(changed.stderr)["error"])
            source.unlink()
            missing = run("--artifact-root", name)
            self.assertEqual(missing.returncode, 1)
            self.assertIn("missing artifact 'packing.md'", json.loads(missing.stderr)["error"])
            self.assertFalse((root / "untrusted-command-marker").exists())
            self.assertEqual(path.read_bytes(), saved)

    def test_artifact_root_and_record_boundaries(self):
        with tempfile.TemporaryDirectory() as name:
            parent = Path(name)
            root = parent / "project"
            root.mkdir()
            outside = parent / "other.txt"
            outside.write_bytes(b"evidence")
            digest = hashlib.sha256(outside.read_bytes()).hexdigest()
            (root / "linked").symlink_to(outside)
            (root / "dir").mkdir()
            state = self.completion()
            path = root / "state.json"
            cases = [
                (None, "no local artifact"), ({}, "no local artifact"),
                ({"file": "wrong"}, "invalid SHA-256"), ({"": digest}, "relative"),
                ({str(outside): digest}, "relative"), ({"../other.txt": digest}, "relative"),
                ({"linked": digest}, "outside"), ({"dir": digest}, "regular file"),
            ]
            for artifacts, message in cases:
                with self.subTest(artifacts=artifacts):
                    state["verification"][0]["artifacts"] = artifacts
                    path.write_text(json.dumps(state))
                    with self.assertRaisesRegex(ValueError, message):
                        checker.inspect(path, root)
            (root / "ok").write_bytes(outside.read_bytes())
            state["verification"][0]["artifacts"] = {"ok": digest}
            path.write_text(json.dumps(state))
            with self.assertRaisesRegex(ValueError, "C2: no local artifact"):
                checker.inspect(path, root)
            for old, message in [({"status": "done"}, "Legacy"), ({"verification": []}, "No passing")]:
                with self.subTest(message=message):
                    if "verification" in old:
                        old = dict(self.state, status="idle", last_result="progress", **old)
                    path.write_text(json.dumps(old))
                    saved = path.read_bytes()
                    with self.assertRaisesRegex(ValueError, message):
                        checker.inspect(path, root)
                    self.assertEqual(path.read_bytes(), saved)

    def test_cli_malformed_and_future_state_unchanged(self):
        for payload in ("{broken", "[]", '{"schema_version":2,"status":"fresh"}'):
            with tempfile.TemporaryDirectory() as name:
                path = Path(name) / "state.json"
                path.write_text(payload)
                result = subprocess.run([sys.executable, str(SCRIPT), str(path)], capture_output=True, text=True)
                self.assertEqual(result.returncode, 1)
                self.assertIn("error", json.loads(result.stderr))
                self.assertEqual(path.read_text(), payload)


if __name__ == "__main__":
    unittest.main()
