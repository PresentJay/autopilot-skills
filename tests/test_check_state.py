import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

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

    def test_resume_plan_after_interruption_and_developer_edits(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            report = root / "guide.md"
            report.write_text("reviewed guide\n")
            source = root / "validator.py"
            source.write_text("partial implementation\n")
            state = self.completion()
            state.update(status="interrupted", last_result="failed")
            state["criteria"] += ["C3", "C4", "C5"]
            guide_hash = hashlib.sha256(report.read_bytes()).hexdigest()
            old_hash = hashlib.sha256(b"previous implementation\n").hexdigest()
            state["verification"][0]["artifacts"] = {"validator.py": old_hash, "old-results.txt": old_hash}
            state["verification"][1]["artifacts"] = {"guide.md": guide_hash}
            state["verification"].append({**state["verification"][0], "criterion": "C3",
                                           "artifacts": {"validator.py": old_hash}})
            state["verification"].append({**state["verification"][1], "criterion": "C4", "artifacts": {}})
            path = root / "state.json"
            path.write_text(json.dumps(state))
            before = {p.name: p.read_bytes() for p in root.iterdir()}
            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(path), "--artifact-root", name, "--resume-plan"],
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(result.stdout)
            self.assertEqual(report["mission_id"], state["mission_id"])
            self.assertEqual(report["target"], state["target"])
            self.assertNotIn("verification", report)
            self.assertNotIn(old_hash, result.stdout)
            plan = report["resume_plan"]
            self.assertEqual(plan["matching_files"], ["C2"])
            self.assertEqual(list(plan["recheck"]), ["C1", "C3", "C4", "C5"])
            self.assertIn("changed artifact 'validator.py'", plan["recheck"]["C1"][0])
            self.assertEqual(plan["recheck"]["C1"][1], "missing artifact 'old-results.txt'")
            self.assertIn("changed artifact 'validator.py'", plan["recheck"]["C3"][0])
            self.assertEqual(plan["recheck"]["C4"], ["no local artifact hashes to check"])
            self.assertEqual(plan["recheck"]["C5"], ["no passing record (no record)"])
            self.assertEqual({p.name: p.read_bytes() for p in root.iterdir()}, before)

    def test_status_returns_running_identity_without_reading_artifacts(self):
        with tempfile.TemporaryDirectory() as name:
            path = Path(name) / "state.json"
            state = self.completion()
            state.update(status="running", run_id="run-7", last_result="progress")
            path.write_text(json.dumps(state))
            with patch.object(checker, "artifact_hash") as file_hash:
                report = checker.inspect(path)
            file_hash.assert_not_called()
            self.assertEqual(report["status"], "running")
            self.assertEqual(report["run_id"], "run-7")
            self.assertEqual(report["target"], state["target"])
            self.assertNotIn("verification", report)

    def test_cli_validates_before_replacing_checkpoint(self):
        with tempfile.TemporaryDirectory() as name:
            path = Path(name) / "state.json"
            candidate = path.with_name("candidate.json")
            state = self.completion()
            path.write_text(json.dumps(state))
            before = path.read_bytes()
            running = dict(state, status="running", last_result="progress", run_id="run-7")
            command = [sys.executable, str(SCRIPT), str(path), "--write-from", str(candidate),
                       "--expect-state", checker.inspect(path)["state_sha256"]]
            for rejected in (dict(running, status="active"), dict(running, last_result="resumed"),
                             dict(running, mission_id="different-mission"), {"status": "paused"}):
                with self.subTest(candidate=rejected):
                    candidate.write_text(json.dumps(rejected))
                    result = subprocess.run(command, capture_output=True, text=True)
                    self.assertEqual(result.returncode, 1, result.stdout)
                    self.assertIn("error", json.loads(result.stderr))
                    self.assertEqual(path.read_bytes(), before)
            candidate.write_text(json.dumps(running) + "\n")
            result = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["run_id"], "run-7")
            self.assertEqual(json.loads(result.stdout)["state_sha256"], checker.inspect(path)["state_sha256"])
            self.assertEqual(path.read_bytes(), candidate.read_bytes())
            self.assertEqual(set(Path(name).iterdir()), {candidate, path})

    def test_save_rejects_unsafe_paths_and_preserves_state_on_replace_error(self):
        with tempfile.TemporaryDirectory() as name:
            path = Path(name) / "state.json"
            candidate = path.with_name("candidate.json")
            link = path.with_name("linked-state.json")
            state = self.completion()
            path.write_text(json.dumps(state))
            before = path.read_bytes()
            expected = checker.inspect(path)["state_sha256"]
            candidate.write_text(json.dumps(dict(state, status="paused")))
            link.symlink_to(path)
            with self.assertRaisesRegex(ValueError, "regular file"):
                checker.save_state(link, candidate, expected)
            with self.assertRaisesRegex(ValueError, "separate file"):
                checker.save_state(path, path, expected)
            with patch.object(Path, "replace", side_effect=OSError("rename failed")):
                with self.assertRaisesRegex(OSError, "rename failed"):
                    checker.save_state(path, candidate, expected)
            self.assertEqual(path.read_bytes(), before)
            self.assertTrue(link.is_symlink())
            self.assertEqual(set(Path(name).iterdir()), {path, candidate, link})

    def test_save_refuses_stale_candidate_after_later_pause(self):
        with tempfile.TemporaryDirectory() as name:
            path = Path(name) / "state.json"
            older = path.with_name("older.json")
            pause = path.with_name("pause.json")
            state = self.completion()
            older.write_text(json.dumps(dict(state, status="running", last_result="progress", run_id="old-run")))
            pause.write_text(json.dumps(dict(state, status="paused")))
            base = checker.save_state(path, older, "missing")
            checker.save_state(path, pause, base["state_sha256"])
            for expected in (base["state_sha256"], "missing"):
                with self.subTest(expected=expected), self.assertRaisesRegex(ValueError, "Saved state changed"):
                    checker.save_state(path, older, expected)
            self.assertEqual(path.read_bytes(), pause.read_bytes())
            self.assertEqual(set(Path(name).iterdir()), {path, older, pause})

    def test_resume_plan_reuses_hash_but_checks_each_expected_version(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name)
            (root / "guide.md").write_bytes(b"new content")
            state = self.completion()
            state["verification"][0]["artifacts"] = {"guide.md": hashlib.sha256(b"old content").hexdigest()}
            state["verification"][1]["artifacts"] = {"guide.md": hashlib.sha256(b"new content").hexdigest()}
            with patch.object(checker, "artifact_hash", wraps=checker.artifact_hash) as file_hash:
                plan = checker.plan_resume(state, root)
            file_hash.assert_called_once_with(root.resolve(), "guide.md")
            self.assertEqual(plan["matching_files"], ["C2"])
            self.assertIn("C1", plan["recheck"])

    def test_resume_plan_preserves_invalid_checkpoint_and_checks_path_boundaries(self):
        with tempfile.TemporaryDirectory() as name:
            parent = Path(name)
            root = parent / "project"
            root.mkdir()
            outside = parent / "private.txt"
            outside.write_bytes(b"outside")
            (root / "link").symlink_to(outside)
            state = self.completion()
            state["verification"][0]["artifacts"] = {"link": hashlib.sha256(b"outside").hexdigest()}
            state["verification"][1]["outcome"] = "fail"
            state.update(status="active", last_result="progress")
            path = root / "state.json"
            path.write_text(json.dumps(state))
            before = path.read_bytes()
            with self.assertRaisesRegex(ValueError, "Unknown status 'active'"):
                checker.inspect(path, root, resume_plan=True)
            self.assertEqual(path.read_bytes(), before)
            state.update(status="paused")
            path.write_text(json.dumps(state))
            with patch.object(Path, "open", wraps=Path.open, autospec=True) as opened:
                plan = checker.plan_resume(state, root)
            opened.assert_not_called()
            self.assertEqual(plan["matching_files"], [])
            self.assertEqual(plan["recheck"]["C1"], ["artifact is outside the root: 'link'"])
            self.assertEqual(plan["recheck"]["C2"], ["no passing record (fail)"])


if __name__ == "__main__":
    unittest.main()
