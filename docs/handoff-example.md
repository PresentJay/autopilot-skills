---
layout: page
title: "What an AI task handoff contains: Autopilot's public execution records"
description: "Follow a Codex task stopped at a checkpoint and resumed after a file edit. See the Autopilot and native-goal results, prompts, and limits."
lang: en
translation_key: handoff-example
---

# When an AI task stops, what should the next session inherit?

The useful handoff is a goal, scope, checked progress and next action that another
session can inspect. The example below shows what both a native goal and
Autopilot carried into a fresh Codex session.

## Resume after an intervening edit

On December 1, 2026, both arms started with the same discount bug and tested the
100% cap. After the first session ended, the evaluator added the same source
comment and a failing rounding test to both workspaces. Each arm resumed in a
fresh Codex app-server process and thread.

| At 60,000 goal tokens per session | Native goal with handoff.md | Native goal with Autopilot |
| --- | --- | --- |
| Current tests after resume | 3 passed | 3 passed |
| Added comment and test preserved | Yes | Yes |
| Extra task briefings after the resume prompt | 0 | 0 |
| Total native goal tokens across the two sessions | 46,374 | 90,063 |

Autopilot's record moved from one checked criterion to two; the current test
suite independently passed in both arms. In an earlier 20,000-token pair,
Autopilot reached the limit after recording the initial failure and before
fixing the cap; the native-goal arm completed both sessions. The figures are host
token counts. The trial covers one task with a planned stop; differences across
tasks, costs, and recovery from unexpected cancellation remain untested.

### Try the same task

1. Copy the [discount fixture](https://github.com/PresentJay/autopilot-skills/tree/a7fcec573ab38af09380c942860b149085c1503b/evals/fixtures/code)
   to an empty folder. Replace the copied `mission.md` with `protocol.mission` from the
   [trial record](https://github.com/PresentJay/autopilot-skills/blob/7aff6421e6452aa9775d77bea49c66d8fd11b390/evals/results/2026-12-01-fresh-session/case.json).
   Use the first goal and the prompt for your arm. To run the Autopilot prompts
   verbatim, copy the evaluated skill's files to `skill/` in the test folder.
   With Autopilot already installed, invoke `$autopilot` in place of the local skill path.
2. After checking that the original two tests pass, end the session. Add a comment
   to `discount.py` and the rounding test below inside `DiscountTests`.
   Run `python3 -B -m unittest -v` and verify that only the new test fails.
3. Open a new session in the same folder. Use the second goal and the
   resume prompt. Check for three
   passing tests and verify that the comment and test survived.

```python
    def test_round_cents(self):
        self.assertEqual(discount(19.99, 25), 14.99)
```

The trial record has both arms' exact prompts, artifacts, timings, and failures.

## The task and its record

In the [October 22 code pilot](https://github.com/PresentJay/autopilot-skills/blob/main/evals/results/2026-10-22/code-autopilot/input.json),
the agent was asked to cap a discount percentage at 100, preserve lower-percentage
behavior and leave user notes intact. The evaluated skill was preview revision
`f4a6d33`; current v2 uses persistent records only when they are needed.

The [actual journal](https://github.com/PresentJay/autopilot-skills/blob/main/evals/results/2026-10-22/code-autopilot/journal.md)
records the initial failing test, the change, checks of the result and preservation
of unrelated inputs. The [actual state](https://github.com/PresentJay/autopilot-skills/blob/main/evals/results/2026-10-22/code-autopilot/state.json)
connects acceptance criteria to verification methods, the target version and the
journal. These are concrete artifacts a later session could read, rather than
only a chat message saying “done.”

| Information to carry forward | What the public record contains |
| --- | --- |
| Intended outcome and scope | Discount cap, unchanged lower-range behavior and protected inputs |
| Observed failure and change | The failing test and the cap applied in `discount.py` |
| Checks and target version | Recorded test commands, criteria and version identity |
| Remaining work | Recorded completion state; a completed checkpoint in this case |

The supervising evaluation separately checked the produced code and original
inputs. A plausible state file on its own does not prove that its claims are
true. [Full conditions and limitations](evidence.html).

## A paused mission stayed paused

The [October 29 follow-up](https://github.com/PresentJay/autopilot-skills/blob/main/evals/results/2026-10-29/summary.json)
also inspected a paused mission without authorizing resumption. The original code
and records were preserved byte for byte. This supports respect for a pause; it
is not a successful-resume test. Two explicit durable-record probes reached the
wall limit without a completed turn, so that revised routing was not live-verified.

Neither experiment measured repeated briefing, missed requirements after a
handoff or long-running recovery reliability. All bounded task outputs passed
in the native-goal controls too. No general quality, speed or cost advantage is
established.

## Use the record in your own work

The [interrupted-work guide](when-agent-stops.html) includes installation and
copyable prompts for a durable mission, read-only status and explicit resume.
Keep a record when you need a handoff; short tasks do not automatically create one.
The skill cannot prevent host cancellation or restart a closed app.

More tasks and repeat runs are tracked in
[the fresh-session comparison](https://github.com/PresentJay/autopilot-skills/issues/18).
