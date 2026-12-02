---
layout: page
title: "Get started"
description: "Install Autopilot in Codex or Claude Code, describe a task and choose when to keep persistent mission records."
lang: en
translation_key: getting-started
---

# Try a handoff in a new chat

With Node.js 22.20 or later installed, run this in an empty folder and choose your agent:

```sh
npx skills add PresentJay/autopilot-skills --skill autopilot
```

Open that folder in Codex and send the first message. In Claude Code, use `/autopilot` in both messages, including `/autopilot resume`.

```text
$autopilot Make a packing list in packing.md. Add passport and pause there. When I resume, add charger and keep anything I wrote.
```

Add `headphones` to `packing.md` yourself. Open a **new chat in the same folder** and send:

```text
$autopilot resume
```

Open `packing.md`. It should now contain passport, headphones, and charger. You can use the same two messages with a task of your own.

## When to keep a record

A task that can finish in the current invocation reads only the skill entrypoint and verifies the requested output, without creating state/journal files or hashing the whole workspace. Persistent records are for cross-session handoffs, recurring monitoring, explicit record requests, or an existing mission. Existing pauses and user edits are always preserved.

An ordinary mission continues through useful checkpoints until verified completion, a blocker, a pause, or a user/host limit. A checkpoint alone is not a reason to stop. `run-once` is explicitly limited to one checkpoint. To continue across turns, explicitly request native goal mode when the host exposes it. Scheduling is a separate host capability.

For a clear one-off task, native goals may be enough. Autopilot adds a reusable mission brief and working record. Faster execution and better outcomes are not established; read the [pilot evidence](evidence.html).
