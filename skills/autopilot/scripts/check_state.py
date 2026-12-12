#!/usr/bin/env python3
"""Inspect an Autopilot checkpoint or explicitly save a validated candidate."""
import argparse
from datetime import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import sys
from tempfile import NamedTemporaryFile

STATUSES = {"fresh", "idle", "running", "interrupted", "escalated", "paused", "done", "aborted"}
RESULTS = {None, "progress", "no_candidate", "no_change", "blocked", "failed", "goal_verified"}


def nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def validate(state):
    if not isinstance(state, dict):
        raise ValueError("State must be a JSON object")
    status = state.get("status")
    if status == "active":
        raise ValueError("Unknown status 'active': use a lifecycle status, such as running for a live run")
    if not isinstance(status, str) or status not in STATUSES:
        raise ValueError("Unknown or missing status")
    if "schema_version" not in state:
        return {"legacy": True, "status": status, "completion_recorded": False,
                "notice": "Legacy state: preserve it; inspect evidence before migration or completion"}
    if type(state["schema_version"]) is not int or state["schema_version"] != 1:
        raise ValueError("Unsupported schema_version; preserve the original state")
    for name in ("cycle_count", "consecutive_failures", "consecutive_idle"):
        value = state.get(name, 0)
        if type(value) is not int or value < 0:
            raise ValueError(f"{name} must be a nonnegative integer")
    result = state.get("last_result")
    if not (result is None or isinstance(result, str)) or result not in RESULTS:
        raise ValueError("Unknown last_result")
    criteria = state.get("criteria")
    if not isinstance(criteria, list) or not all(nonempty(c) for c in criteria):
        raise ValueError("criteria must be an array of nonempty IDs")
    if len(set(criteria)) != len(criteria):
        raise ValueError("Duplicate criterion IDs")
    records = state.get("verification")
    if not isinstance(records, list):
        raise ValueError("verification must be an array")
    checked = {}
    for record in records:
        if not isinstance(record, dict):
            raise ValueError("Each verification must be an object")
        criterion = record.get("criterion")
        if not nonempty(criterion) or criterion not in criteria or criterion in checked:
            raise ValueError("Verification has an unknown or duplicate criterion")
        outcome = record.get("outcome")
        if outcome not in ("pass", "fail", "unverified"):
            raise ValueError("Verification outcome must be pass, fail, or unverified")
        if outcome == "pass" and not all(nonempty(record.get(k)) for k in
                                          ("method", "target_version", "evidence")):
            raise ValueError("Passing verification needs method, target_version, and evidence")
        checked[criterion] = outcome
    complete = bool(criteria) and all(checked.get(c) == "pass" for c in criteria)
    if result == "goal_verified" and not complete:
        raise ValueError("goal_verified requires passing evidence for every criterion")
    if status == "done" and result != "goal_verified":
        raise ValueError("done requires last_result goal_verified, not an empty search or cycle limit")
    if status != "fresh" and not nonempty(state.get("mission_id")):
        raise ValueError("A started mission needs mission_id")
    if status == "running" and (not nonempty(state.get("run_id")) or not nonempty(state.get("target"))):
        raise ValueError("A running checkpoint needs run_id and target identity")
    for name in ("last_run_at", "cycle_started_at", "next_wakeup_at"):
        value = state.get(name)
        if value is not None:
            if not nonempty(value):
                raise ValueError(f"{name} must be an ISO timestamp or null")
            try:
                stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
                if stamp.tzinfo is None:
                    raise ValueError("Timezone is required")
            except ValueError as exc:
                raise ValueError(f"{name} must include an ISO date, time, and timezone") from exc
    if state.get("next_wakeup_at") is not None:
        schedule = state.get("schedule")
        if not isinstance(schedule, dict) or not nonempty(schedule.get("id")) or schedule.get("next_run_at") != state["next_wakeup_at"]:
            raise ValueError("next_wakeup_at requires the confirmed schedule ID and matching next_run_at")
    return {"legacy": False, "status": status, "completion_recorded": result == "goal_verified" and complete,
            "criteria": len(criteria), "passed": sum(v == "pass" for v in checked.values()),
            "notice": "Record structure checked; verify actual evidence and current target versions separately"}


def resolve_artifact_root(root):
    root = Path(root).resolve(strict=True)
    if not root.is_dir():
        raise ValueError("Artifact root must be a directory")
    return root


def artifact_hash(root, name):
    try:
        path = (root / name).resolve(strict=True)
    except FileNotFoundError:
        raise ValueError(f"missing artifact {name!r}") from None
    if root not in path.parents:
        raise ValueError(f"artifact is outside the root: {name!r}")
    if not path.is_file():
        raise ValueError(f"expected a regular file: {name!r}")
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def artifact_issues(artifacts, root, hashes):
    if not isinstance(artifacts, dict) or not artifacts:
        yield "no local artifact hashes to check"
        return
    for name, expected in artifacts.items():
        if not nonempty(name) or Path(name).anchor or ".." in Path(name).parts:
            yield f"expected a relative artifact path inside the root: {name!r}"
            continue
        if not isinstance(expected, str) or not re.fullmatch(r"[0-9a-f]{64}", expected):
            yield f"invalid SHA-256 for {name!r}"
            continue
        if name not in hashes:
            try:
                hashes[name] = artifact_hash(root, name), None
            except (OSError, RuntimeError, ValueError) as exc:
                hashes[name] = None, str(exc)
        actual, error = hashes[name]
        if error:
            yield error
        elif actual != expected:
            yield f"changed artifact {name!r}; recheck the affected criterion"


def check_artifacts(state, root):
    root = resolve_artifact_root(root)
    hashes = {}
    count = 0
    for record in state["verification"]:
        if record["outcome"] != "pass":
            continue
        issue = next(artifact_issues(record.get("artifacts"), root, hashes), None)
        if issue is not None:
            raise ValueError(f"{record['criterion']}: {issue}")
        count += len(record["artifacts"])
    if not count:
        raise ValueError("No passing records with local artifact hashes to check")
    return count


def plan_resume(state, root):
    root = resolve_artifact_root(root)
    records = {record["criterion"]: record for record in state["verification"]}
    hashes = {}
    matching_files = []
    recheck = {}
    for criterion in state["criteria"]:
        record = records.get(criterion)
        if record is None or record["outcome"] != "pass":
            outcome = record["outcome"] if record else "no record"
            reasons = [f"no passing record ({outcome})"]
        else:
            reasons = list(artifact_issues(record.get("artifacts"), root, hashes))
        if reasons:
            recheck[criterion] = reasons
        else:
            matching_files.append(criterion)
    return {"matching_files": matching_files, "recheck": recheck}


def summarize(state):
    report = validate(state)
    for key in ("mission_id", "run_id", "target"):
        if nonempty(state.get(key)):
            report[key] = state[key]
    return report


def save_state(path, candidate, expected):
    if path.is_symlink() or (path.exists() and not path.is_file()):
        raise ValueError("State destination must be a regular file or a new path")
    if path.exists() and path.samefile(candidate):
        raise ValueError("Write the candidate to a separate file")

    content = candidate.read_bytes()
    report = summarize(json.loads(content.decode("utf-8")))
    if report["legacy"]:
        raise ValueError("State candidate must use schema_version 1")
    staged = None
    try:
        with NamedTemporaryFile(dir=path.parent, prefix=".autopilot-state-", delete=False) as stream:
            staged = Path(stream.name)
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        current = inspect(path) if path.exists() else {"state_sha256": "missing"}
        if current["state_sha256"] != expected:
            raise ValueError("Saved state changed; inspect it before preparing another candidate")
        if current.get("mission_id") and current["mission_id"] != report.get("mission_id"):
            raise ValueError("Candidate belongs to a different mission")
        staged.replace(path)
    finally:
        if staged is not None:
            staged.unlink(missing_ok=True)
    return {**report, "state_sha256": hashlib.sha256(content).hexdigest()}


def check_saved_handoff(path, state):
    if state.get("schema_version") != 1 or state["status"] != "paused":
        raise ValueError("A saved handoff needs a current paused state")
    records = (path.parent / "mission.md", path.parent / "journal.md")
    for record in records:
        if record.is_symlink() or not record.is_file():
            raise ValueError(f"Expected a regular handoff file: {record.name}")
    mission, journal = (record.read_text(encoding="utf-8") for record in records)
    mission_id = state["mission_id"]
    if re.findall(r"^\*\*Mission ID\*\*:[ \t]*(.*)$", mission, re.M) != [mission_id]:
        raise ValueError("Mission ID does not match the saved state")
    if re.findall(r"^\*\*Mode\*\*:[ \t]*(.*)$", mission, re.M) != ["paused"]:
        raise ValueError("Mission mode does not match the paused state")
    entries = re.split(r"^## ", journal, flags=re.M)
    heading, _, entry = entries[-1].partition("\n")
    if len(entries) < 2 or heading != f"Handoff: {mission_id} / paused":
        raise ValueError("Latest journal entry does not match the paused mission")
    if not re.search(r"^- Next:[ \t]+\S", entry, re.M):
        raise ValueError("Latest journal entry needs a next action")


def inspect(path, artifact_root=None, saved_handoff=False, *, resume_plan=False):
    path = Path(path)
    if saved_handoff and (path.parent.is_symlink() or path.is_symlink()):
        raise ValueError("Expected a handoff path without symlinked records")
    if saved_handoff and not path.is_file():
        raise ValueError(f"Expected a regular handoff file: {path.name}")
    content = path.read_bytes()
    state = json.loads(content.decode("utf-8"))
    report = summarize(state)
    report["state_sha256"] = hashlib.sha256(content).hexdigest()
    if saved_handoff:
        check_saved_handoff(path, state)
        report["saved_handoff"] = True
    if resume_plan:
        if artifact_root is None:
            raise ValueError("--resume-plan requires --artifact-root")
        if report["legacy"]:
            raise ValueError("Legacy state: resume plan unavailable; inspect existing evidence")
        report["resume_plan"] = plan_resume(state, artifact_root)
        report["notice"] = "Matching files cover recorded paths only; check current scope and evidence before reuse"
        return report
    if artifact_root is not None:
        if report["legacy"]:
            raise ValueError("Legacy state: local artifact hashes unavailable")
        report["matched_artifacts"] = check_artifacts(state, artifact_root)
        report["notice"] = "File hashes for passing records match; commands and conclusions were not verified"
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("state", type=Path, help="State file to inspect or save")
    parser.add_argument("--artifact-root", type=Path, metavar="DIR",
                        help="Check the SHA-256 of files in passing records under this directory")
    parser.add_argument("--saved-handoff", action="store_true",
                        help="Also check mission.md and the latest journal.md entry for a new save")
    parser.add_argument("--resume-plan", action="store_true",
                        help="List every criterion needing a recheck and those whose recorded files match")
    parser.add_argument("--write-from", type=Path, metavar="CANDIDATE",
                        help="Validate and atomically save the contents of a separate candidate file")
    parser.add_argument("--expect-state", metavar="SHA256_OR_MISSING",
                        help="Require the state_sha256 observed before editing, or missing for a new state")
    args = parser.parse_args()
    if args.write_from is not None and (
        args.artifact_root is not None or args.resume_plan or args.saved_handoff
    ):
        parser.error("--write-from cannot be combined with inspection flags")
    if (args.write_from is None) != (args.expect_state is None):
        parser.error("--write-from and --expect-state must be used together")
    if args.expect_state is not None and args.expect_state != "missing" and not re.fullmatch(
        r"[0-9a-f]{64}", args.expect_state
    ):
        parser.error("--expect-state requires a lowercase SHA-256 or missing")
    try:
        if args.write_from is not None:
            report = save_state(args.state, args.write_from, args.expect_state)
        else:
            report = inspect(args.state, args.artifact_root, args.saved_handoff, resume_plan=args.resume_plan)
        print(json.dumps(report, ensure_ascii=False))
    except (OSError, RuntimeError, ValueError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
