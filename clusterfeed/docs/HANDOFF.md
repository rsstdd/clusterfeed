# Handoff

State on 2026-12-29: the plan is complete, and no application code exists.

## Contents

| Path | Purpose |
| --- | --- |
| `docs/plan/BRIEF.md` | Decisions, architecture, domain rules, security, agent system, risks |
| `docs/plan/BACKLOG.md` | 5 epics, 18 stories, 99 tasks, 176 hours |
| `docs/reference/spreadsheet-script.js` | Script of the current spreadsheet. It shows existing behavior; do not port it line by line. |
| `fixtures/golden/` | Generated entries, a reference calculation, and its expected output |
| `tools/backlog/` | Script that creates the GitHub milestones, labels, and 23 issues |

The two plan files are exports, and this repository is now their source of truth. The diagrams became plain text in the export.

## Order of work

1. S1, monorepo and boilerplate (20 h)
2. S18, coding agent system (10 h)
3. S2, walking skeleton (9 h), which ends with gate G0

S18 adapts the skills from https://github.com/rsstdd/technical-tts. Clone that repository beside this one and read it only.

## Known facts

- The Leptos guide from Tauri targets version 0.6, and this plan uses 0.8. S1 must check the gap.
- The plan needs no WebSockets: clients poll through the Vercel `/api` forward.
- `golden_totals.py` reproduces the spreadsheet rules. Its results matched a test copy of the spreadsheet that held these generated entries.

## Open points

- The backlog names Windows and macOS as development systems. Development now happens in WSL, so the owner must decide whether S1-AC1 also covers Linux.
- WSL builds the web application, the server, and the Linux checks. The Windows build runs on Windows or in CI. The macOS and iOS simulator builds need a Mac or CI.
- Nobody has compiled any part of the plan, and no version combination is proven.
- The repository is https://github.com/rsstdd/clusterfeed. The name `clusterfeed` on crates.io and Vercel is unconfirmed.
- `create_issues.py` passed a test against a simulated GitHub only. Run it without `--create` first.
