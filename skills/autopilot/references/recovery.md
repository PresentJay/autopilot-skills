# Status, pause, and recovery

## Find the current record

Use an explicitly supplied record path if it belongs to this task. By default,
inspect the project-relative `.autopilot.log/` record and any immediate record
directories under `.autopilot.log/handoffs/`. Do not follow symlinked records
or search elsewhere for a candidate. Treat known custom paths as explicit
locations and preserve them. A handoffs directory by itself is not a root record.

For an unqualified command, choose the sole unfinished record. Completed
records remain in place and do not compete with it. If several unfinished
records could match, ask which one. If any record is partial or malformed,
report it and stop before guessing an owner or writing. A legacy record or
unknown ownership needs inspection. If there are only completed records,
`resume` reports that no task is waiting and `status` may summarize the
completed work. A stopped or aborted task may not be silently reopened.
For `save`, follow [save.md](save.md) when starting a new task.

Status is read-only. Read the current state and latest journal without modifying
files, checking for updates, scheduling work, or running target checks. Report
stored verification as historical evidence, not a new verification.

For resume/heal:

1. Honor a stored pause, abort, or user stop before any recovery. Only an explicit
   resume authorizes resuming a paused mission. A diagnostic request never does.
2. Resolve the record as above. If no record exists, ask for the original
   folder or record path and stop. Never start a replacement mission on
   resume. Start with the mission, state, and latest journal.
   Read older entries only to resolve a missing checkpoint, scope, or ownership detail.
   Check host status and the target revision. Never take over on age alone.
3. Inspect pre-existing edits, partial results, and externally created artifacts.
   Preserve them. Verify which work already succeeded before retrying.
4. Keep compatible user edits and continue. If ownership is uncertain or an edit
   conflicts with the mission, report the conflict and hand off without clearing files.
5. Continue from the last checked checkpoint. Revalidate any evidence affected by
   intervening changes. If passing records include local artifact hashes, compare
   them with `check_state.py <state-file> --artifact-root <project-dir>` using
   the current mission's allowed directory. Recheck changed or missing evidence
   against the actual target. Do not replay a write solely because its response was lost.

On explicit resume, give a brief update in the user's language before the
next edit. Use **Last checked** (what passed then), **Changed** (what changed
and any recheck result or gap), **Next** (one action or blocker). Keep going
within the original scope unless blocked. A missing hash is not a match.
A mismatch means a file changed, not that a test failed. Never execute stored
commands blindly. Use the project's trusted checks and record current results.

On resume, maintain the authorized journal separately from task files.
Before edits, check the journal location per [start.md](start.md), including
existing records that might now be tracked. Follow [cycle.md](cycle.md) to
append the result, refresh evidence and update state. Before reporting, check
that the mode and remaining work in `mission.md` agree with `state.json`
and the latest journal entry. Update all three on completion (`done`). A task file limit still applies to the
task. If writing records is forbidden or fails, preserve them and explicitly
report that the saved checkpoint is stale. Never claim it was advanced.

`heal` requests diagnosis and safe recovery, not permission to discard work.
No automatic `git restore .`, `git clean -fd`, reset, stash, or document revision
replacement. Use a confirmed owned patch/revision only when an actual rollback
is authorized. Retain failed working directories and notes for inspection.

## Legacy v1 compatibility

The read-only state checker recognizes a state with no schema_version as legacy.
Do not rewrite it for status. Before migration, save an exact backup to a unique
file next to the state. If backup/validation fails, leave the original untouched.
Never migrate all projects or an active other session automatically.

When an authorized resume needs new fields, preserve unknown legacy fields and
old history. Add schema_version 1, a mission_id, target identity, criterion IDs,
and actual verification records. A legacy `done` or terminal marker alone is
not verified completion: inspect the old evidence, or leave criteria unresolved.
Do not fabricate checks to make a state validate. Save atomically and validate
before proceeding. Malformed or unknown future schemas require diagnosis rather
than reset-to-default. Backup paths belong in the handoff.

Read Q1–Q10 as old mission input. In particular:

- Q8 `frequency: every-cycle` / `threshold-only` becomes advisory-only, never a
  claim to execute compaction. Native host compaction owns conversation history.
- Q5 L1/L2/L3/L4 are historical scope hints, not new grants of access. L3 does not
  override the current user's PR approval rule. A diff cap limits scope only.
- Continuous missions need an explicit ongoing objective; no candidate is not
  proof of completion. Bounded counts still require acceptance checks.
- A stored next_wakeup_at is historical until an actual live schedule is checked.

Retain the existing journal_root and milestone directory. Milestones are optional
records of verified outcomes, including research/document completion. Never
rewrite old milestones or reconstruct deleted ones from an unverified marker.
