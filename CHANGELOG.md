# Changelog

All notable changes to autopilot-skills are documented here.

Format follows [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/) and the project uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [2.2.0] — 2026-12-12

Existing version 2 records need no migration.

### Added
- List criteria that need rechecking after an interruption and hash each recorded path once per inspection.
- Resume from the checker summary and the latest handoff. The summary includes checkpoint identity and a state fingerprint.
- Validate a candidate with `--write-from` and use `--expect-state` to protect newer saved decisions from stale writes.

## [2.1.0] — 2026-12-12

Existing version 2 records need no migration. Keep
older results without hashes as historical evidence and recheck before reuse.

### Added
- Save an ordinary task and pause it with `save`. Show the previous checks, changes and next action on resume.
- Save another task in the same folder after completion while keeping past handoffs. Verify the mission, state and latest journal entry before reporting a save.
- Check Git visibility for each planned record file and suggest a local exclude rule without modifying user configuration.
- Try the handoff on all four homepages and copy global or project install commands and guide prompts.
- Update the showcase form for v2 and document a controlled fresh-session recovery case for Codex.
- Try a first handoff in an empty folder, then resume in a new chat after editing the file.
- Optionally check SHA-256 hashes on local evidence when resuming a mission.

### Changed
- Keep readers on the same guide when switching languages and label links to language homepages when a translation is unavailable.
- Describe interrupted work and repeated briefing in skill discovery metadata without changing mission activation or execution behavior.
- Add English/Korean interrupted-work guides and a public-record case, with current evidence limits and native-goal/unlazy comparisons.
- Give documentation page-specific search/share metadata, reciprocal language alternatives, a sitemap and a social preview; verify the rendered Pages output in CI.

## [2.0.0] — 2026-10-29

### Changed
- Execute bounded tasks directly without mandatory state/journal files, workspace hash inventories, or extra references. Load durable-mission instructions only for existing/persistent work; retain verification and pause/ownership checks.
- Use host-native goals, scheduling, and context management when actually available; otherwise continue within the current execution limits and leave a manual handoff.
- Support code, research, documents, and monitoring equally with outcome-specific acceptance checks.
- Replace the monolithic procedure with a concise entrypoint and conditional start, cycle, recovery, profile, and host references.
- Preserve user work during recovery; remove blanket restore/clean, automatic L3 merges, and self-updating during missions.
- Distinguish no candidates, successful no-change, blocked access, and verified completion.
- Move skill version to metadata.version and align package metadata, docs, templates, and CI.

### Added
- Publish an English-first preview site, multilingual entry pages, a matched native-goal pilot, and contribution guidance.
- Read-only state diagnosis with legacy compatibility, completion record validation, and confirmed schedule fields.
- Negative tests for false completion and non-destructive legacy inspection; package/reference validation.
- Codex UI metadata with normal skill discovery retained.

### Migration
- V1 missions and journals remain readable. Status never migrates state; authorized resume requires an exact backup before adding v2 fields.
- Legacy completion markers and next-wakeup times require actual evidence/host confirmation. No existing mission is migrated during installation.
- New mission/state templates replace the old mandatory Q1–Q10 interview. No custom daemon, scheduler, or MCP server is included.

### Evidence and limits
- In the small-task follow-up, aggregate native-goal tokens fell 21.8% against the previous preview, but the document task increased 18.0% and the strong native-goal control used less overall. This is not a general saving or quality claim.
- The three bounded tasks and pause preservation were checked. Explicit durable-record probes timed out before agent output; long-session handoff effectiveness and broader host compatibility remain unverified. See the public evidence page and evaluation artifacts.

## [1.3.0] — 2026-05-05

### Changed
- **Q8 reframed as "compaction strategy" (truth-in-spec).** Earlier versions promised the skill would call built-in `/compact`, but the agent has no tool to invoke a slash command. Q8 now offers `auto-suggest` (default; surfaces a `📦 /compact suggested` advisory once threshold is crossed), `cron-promote` (recommend `/schedule` cron for genuinely long missions, where each scheduled run is a fresh session), and `off`. No silent failure when prompt-too-long is approaching — the user is told.
- **Phase 8 NEXT no longer pretends to compact.** Step 2 now appends the advisory to cycle output and writes `kind: "advisory"` (not `"compaction"`) to `state.json.compaction_history`.
- **Phase 0.5 boundary clarified.** Phase 0.5 (resume + update check) is meaningful only at invocation boundaries (fresh `/autopilot` call or `ScheduleWakeup` re-fire). Multiple cycles in a single conversation turn — without a wakeup boundary between them — is batch execution, not self-driving. Documented explicitly.

### Added
- **Quick boot (`--quick` / `/autopilot quick`).** All Q's default-pre-filled with safe values (continuous, defaults, L2, 15m, etc.); Q1 still required. Single summary, single confirm — total one-turn boot. Cuts the 10-question interview to one decision when the user already knows what they want.

### Notes
- Long-running self-drive in a single session is structurally bounded by harness limits (no programmatic compaction). Use Q6=`1h+` to promote to `/schedule` cron — each cron firing is a fresh session, no compaction needed.
- `state.json.compaction_history` schema is non-breaking — old entries with `kind: "every-cycle"` are read as advisories.

## [1.2.0] — 2026-05-02

### Added
- **`/autopilot version` user signal** (aliases: `--version`, `-v`) — prints installed version from frontmatter, latest available from GitHub releases (uses Q9 24h cache, falls back to one live 5s call), source URL, and an update hint. Diagnostic-only: does not run a cycle, schedule a wakeup, or modify files.
- **Version line in `/autopilot status`** — first line of status output now shows `autopilot v<installed>` for at-a-glance version visibility.

### Changed
- SKILL.md frontmatter `version`: 1.1.0 → 1.2.0.

### Notes
- The version check reuses the same `state.json.last_update_check_at` / `available_version` cache as Q9, so calling `/autopilot version` does not trigger an extra API request when the cache is fresh.
- Fail-open: if the live GitHub API call errors or times out, output prints `latest: unknown (offline)` and skips the update hint instead of blocking.

## [1.1.0] — 2026-04-28

### Added
- **Q9. Update policy** — every-boot / every-24h / weekly / off check against GitHub releases. On detection: notify (passive) / prompt (default; runs `npx skills update` on confirm) / silent-auto. 24h cache via `state.json.last_update_check_at`.
- **Q10. Resume policy** — controls self-healing after interruption. `auto-resume` (default), `prompt-confirm`, or `manual-only`. Stale threshold tunable (2x / 4x / 8x cadence).
- **Phase 0.5 — Resume + update check** — runs after boot check and before DISCOVER. Detects 5 failure modes (crashed mid-cycle, missed wakeups, schedule lost, paused, escalated) and recovers per Q10.
- **User signals** — `/autopilot resume`, `/autopilot heal`, `/autopilot status` for explicit recovery / diagnosis.
- **Heartbeat fields** in `state.json`: `last_run_at`, `next_wakeup_at`, `cycle_started_at`. Enables interruption detection.
- **`interruption_history`** in `state.json` — audit trail of every recovery event.

### Changed
- SKILL.md frontmatter `version`: 1.0.0 → 1.1.0.
- Output protocol gains two new terminal tokens: `AUTOPILOT_RESUMED`, `AUTOPILOT_UPDATED`.
- Mission interview is 10 questions (was 8). Q9 and Q10 default to safe values (`every-24h` + `prompt`, `2x-cadence` + `auto-resume`).

### Notes
- The update check fails open: if GitHub API errors or times out (5s cap), the cycle continues without blocking.
- The resume check writes to `state.json.interruption_history` for post-mortem visibility.

## [0.1.0] — 2026-04-28

### Added
- Initial release of the `autopilot` skill.
- 8-question boot interview (mission, mode, allow paths, forbidden zones, risk tier L1-L4, cadence, escalation, auto-compaction).
- 8-phase cycle: DISCOVER → TRIAGE → ANALYZE → PLAN → EXECUTE (safe) → VERIFY → LEARN → NEXT.
- Safety policy enforced every phase: forbidden zones, pre-execute deny-list, NOT-OK pattern auto-grow.
- Storage: `.autopilot.log/` (mutable) + `.autopilot.milestones/` (fixed).
- Milestone auto-promotion on PR-merged / bounded-complete / first-zero-defect / novel-NOT-OK.
- Cadence menu: immediate / 2m / 5m / 15m (default) / 30m / 1h+ → /schedule cron / manual.
- Templates: `mission.md`, `state.json`, `journal-entry.md`, `proposal.md`, `milestone.md`.

[Unreleased]: https://github.com/PresentJay/autopilot-skills/compare/v2.2.0...HEAD
[2.2.0]: https://github.com/PresentJay/autopilot-skills/compare/v2.1.0...v2.2.0
[2.1.0]: https://github.com/PresentJay/autopilot-skills/compare/v2.0.0...v2.1.0
[2.0.0]: https://github.com/PresentJay/autopilot-skills/compare/v1.3.0...v2.0.0
[1.3.0]: https://github.com/PresentJay/autopilot-skills/compare/v1.2.0...v1.3.0
[1.2.0]: https://github.com/PresentJay/autopilot-skills/compare/v1.1.0...v1.2.0
[1.1.0]: https://github.com/PresentJay/autopilot-skills/compare/v0.1.0...v1.1.0
[0.1.0]: https://github.com/PresentJay/autopilot-skills/releases/tag/v0.1.0
