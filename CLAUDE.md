# Clusterfeed

<!-- agent-pairing:start -->
@AGENTS.md
<!-- agent-pairing:end -->

Clusterfeed is an offline-first baby feeding, pumping, and diaper tracker for two caregivers, written in Rust.

This file is a starter. Story S18 replaces it with the full agent system.

Read these files before the first edit:

- @docs/HANDOFF.md for the current state, open points, and next step
- `docs/plan/BACKLOG.md` for the story in progress
- `docs/plan/BRIEF.md` for the sections that the story touches

## Rules

- When sources conflict, use this order: newest accepted ADR, brief, backlog, this file. Report the conflict; never resolve it silently.
- Work on one story at a time. Present a plan and wait for approval before you edit files.
- Ask before you merge, rewrite pushed history, add a dependency that the brief does not name, deploy, delete data, or leave the scope of the story.
- The repository is public. Use generated data only. Never read or add real entries, keys, server addresses, or personal names.
- Never weaken encryption, validation, or a test to make a check pass.
- Report a check as passed only if it ran. Report every other check as "not run".
- Follow the official Rust Style Guide, with small functions and descriptive names. Write comments only for reasons that the code cannot show.
- Propose Conventional Commit messages with a first line of 50 characters or fewer, and add no author trailer.
