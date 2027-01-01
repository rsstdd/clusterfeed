# AGENTS.md

Clusterfeed is an offline-first baby feeding, pumping, and diaper tracker for two caregivers. It is a Rust workspace with
a Leptos web application built by Trunk, a planned Axum server, and planned Tauri applications. Most crates are still
empty packages.

## Project routing

| When | Read |
| --- | --- |
| Deciding which crate owns a change | "Repository layout" in `docs/plan/BRIEF.md` |
| Changing entry types, storage, or a calculation | "Domain model" in `docs/plan/BRIEF.md`, and `fixtures/golden/` for the expected totals |
| Changing the interface | `crates/tracker-ui/src/lib.rs` and its browser test, `crates/tracker-ui/tests/app.rs` |
| Changing startup or the service worker | `apps/web/src/main.rs` and `apps/web/index.html` |
| Touching keys, encryption, sync, logs, or import | "Security and privacy" and "Changes that the owner reads line by line" in `docs/plan/BRIEF.md` |

## Commands

Run these from the repository root. They skip `apps/native`, which needs desktop libraries on Linux.

- One test: `cargo nextest run -p <package> <test name>`
- All checks: `cargo fmt --check && cargo clippy --all-targets -- -D warnings && cargo nextest run && cargo test --doc`
- Golden totals: `(cd fixtures/golden && python3 golden_totals.py | diff - expected-totals.txt)`
- Run it end to end: `cd apps/web && trunk serve`, then open <http://127.0.0.1:8080>

These commands skip the browser test in `crates/tracker-ui/tests/`, because it compiles only for WebAssembly and needs a
test runner and a browser driver. Report it as not run unless you ran it.

## Quality bar

- No confirmed entry is ever lost: a save reaches device storage before the screen confirms it.
- Daily totals match the spreadsheet exactly.
- A tap shows its confirmation within 100 ms at the 95th percentile, offline, on the older phone.
- A cold start reaches a usable log screen within 1.5 s.
- Action targets measure at least 44 by 44 points, VoiceOver reads every control, and text accompanies any color that
  carries meaning.
- Production code never calls `unwrap` or `expect`. Library crates return typed errors.
