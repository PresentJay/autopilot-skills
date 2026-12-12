---
layout: page
title: "Mission and evidence"
description: "Define a mission outcome, allowed scope, acceptance criteria and stopping conditions for code, research or documents."
lang: en
translation_key: mission-schema
---

A task that can finish in the current invocation reads only the skill entrypoint and verifies the requested output, without creating state/journal files or hashing the whole workspace. Persistent records are for cross-session handoffs, recurring monitoring, explicit record requests, or an existing mission. Existing pauses and user edits are always preserved.

V2 records outcome, scope and authorization, acceptance criterion IDs, execution/stopping conditions, and storage in `mission.md`. Use the packaged template rather than a fixed ten-question interview.

`state.json` uses `schema_version: 1` and records mission/run IDs, target, criterion IDs, verification records, status, and the last result. Evidence identifies the method and target version. By default the checker validates record structure. With `--artifact-root DIR`, it compares local files with the SHA-256 hashes in passing records. Review the actual output to judge whether it meets the criterion.

In the unreleased version, add `--resume-plan` with `--artifact-root DIR` to see which criteria need rechecking and which recorded files still match. Check for changed requirements and new inputs before reusing earlier results.

Keep `.autopilot.log/` or the existing custom journal path. V1 Q1–Q10 missions remain readable. Status is read-only; before an authorized migration, make an exact backup and preserve unknown fields and history.

Read the current templates and conditional instructions in the packaged skill. No existing project state is migrated during installation.
