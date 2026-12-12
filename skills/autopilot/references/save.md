# Save the current task and stop

Use the active conversation, including ordinary work started without this
skill. If the task or intended next step is ambiguous, ask one focused question
before writing. Do not infer new permissions from a plan or an old record.

1. Inspect only the relevant files and existing records. Resolve the record
   directory per [recovery.md](recovery.md#find-the-current-record). If the active
   record belongs to this task, reuse it once no other live run owns it. Use
   `.autopilot.log/` for the first handoff. When existing records are all
   verified complete and this is clearly a different task, keep those files
   in place and create a fresh `.autopilot.log/handoffs/<new-mission-id>/`.
   Use a unique ID safe as a directory name. Never overwrite a different,
   live, terminal, malformed or legacy mission. If ownership or task identity
   is unclear, stop and ask. A stored stop or abort still applies to its task.
   Follow [start.md](start.md#before-writing-records) before writing any record.
2. Save `mission.md` with the outcome, scope, protected edits, criteria,
   remaining work and stop conditions. Set mode to paused. Append a concise
   entry to the journal with the latest observation and one concrete next
   action. Write it in `journal.md` under `## Handoff: <mission-id> / paused`
   with a `- Next: <action>` line. Use the same action in `mission.md`.
   Distinguish task file limits from permission to maintain the
   handoff itself in this directory. Record both. Keep existing history and IDs.
3. Follow [cycle.md](cycle.md) for evidence and atomic state writes. For a new
   record use the [state template](../templates/state.json), a stable mission
   ID, target, criterion IDs and `status: paused`. Only carry forward a pass
   for the exact revision actually checked. Include local SHA-256 hashes for
   the relevant checked files. Use `unverified` for missing or stale evidence.
   Do not run pending work, tests on the target, or unrelated checks to fill gaps.
4. Validate the saved state with `python3 <skill-dir>/scripts/check_state.py
   <state-file> --saved-handoff`. If validation fails, report what was saved
   and what is missing. On success, name the directory, the next action and
   the explicit resume command for
   this host. If Git may pick up the records, include the local exclusion
   hint from start.md. Stop. Do not edit task files, stage changes or schedule work.
