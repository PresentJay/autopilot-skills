---
layout: page
title: "Get started"
description: "Install Autopilot in Codex or Claude Code, describe a task and choose when to keep persistent mission records."
lang: en
translation_key: getting-started
---

# Try a handoff in a new chat

Choose one command with Node.js 22.20 or later. For a project install, run it in the target folder. Select your agent.

**All projects · recommended for personal use**

```sh
npx skills add PresentJay/autopilot-skills --skill autopilot -g
```

**This project only**

```sh
npx skills add PresentJay/autopilot-skills --skill autopilot
```

## Save and resume a task

Open a new chat and confirm 2.1.0 with `$autopilot version` in Codex or `/autopilot version` in Claude Code. Check that `python3 --version` works in your shell.

Open an empty folder with Autopilot installed. In a regular chat, send this message first.

```text
Write passport in packing.md. When I explicitly resume, add charger and keep my edits. Stop after passport for now.
```

**Codex**

```text
$autopilot save
```

**Claude Code**

```text
/autopilot save
```

Save in the same conversation. Wait for confirmation, then add `headphones` to `packing.md` yourself. Resume in a **new chat in the same folder**.

**Codex**

```text
$autopilot resume
```

**Claude Code**

```text
/autopilot resume
```

Check for passport, headphones and charger. Look for the previous check, any changes and the next action.

Keep `.autopilot.log/` private. If Git sees the directory, check the local exclusion advice before staging. A missing record requires the original folder.

Once your task is complete, you can save a different task from the same folder. Autopilot keeps the completed record and saves the new one separately.

Tried your own task? [Share what carried over or where it stopped](https://github.com/PresentJay/autopilot-skills/issues/new?template=showcase.yml). Keep private records out of the issue.

## When to keep a record

A task that can finish in the current invocation reads only the skill entrypoint and verifies the requested output, without creating state/journal files or hashing the whole workspace. Persistent records are for cross-session handoffs, recurring monitoring, explicit record requests, or an existing mission. Existing pauses and user edits are always preserved.

An ordinary mission continues through useful checkpoints until verified completion, a blocker, a pause, or a user/host limit. A checkpoint alone is not a reason to stop. `run-once` is explicitly limited to one checkpoint. To continue across turns, explicitly request native goal mode when the host exposes it. Scheduling is a separate host capability.

For a clear one-off task, native goals may be enough. Autopilot adds a reusable mission brief and working record. Faster execution and better outcomes are not established; read the [pilot evidence](evidence.html).
