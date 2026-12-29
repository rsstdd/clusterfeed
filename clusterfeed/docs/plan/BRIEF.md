# Baby Feeding Tracker in Rust: epic and engineering brief

Exported 2026-12-29.

## Recommendation

Build a Leptos interface in Rust, ship it first as a progressive web app (PWA) for both iPhones, and later wrap the same interface in Tauri for Windows and macOS. A self-controlled Axum server on a free US machine synchronizes encrypted changes and sends reminders. At 5 hours a week, the PWA enters daily use after about 21 weeks.

- **Release 1, PWA:** both caregivers log offline, share data, and receive reminders.
- **Release 2, reports:** totals, trends, and the pediatric report replace the spreadsheet.
- **Release 3, native:** Tauri applications for Windows and macOS reuse the same Rust code.
- **The spreadsheet stays in service** until a 14-day parallel run in Release 2 shows no lost entry and no different total.

### Decisions made

| Topic | Decision | Consequence |
| --- | --- | --- |
| Order | PWA first, native application with Tauri as the end goal | Leptos builds the interface, because Tauri documents it and both targets share one build |
| Server | Own Axum server on a free US machine | Full control, and full responsibility for updates |
| Desktop | Windows and macOS; a Mac is available for builds | No signing fee, but the first start shows a warning |
| Phones | Two recent iPhones on the current iOS | Web push works on both |
| Reminders | Both caregivers receive them | Feeds only; each device subscribes on its own |
| Privacy | End-to-end encryption; recovery code in a password manager and on paper | Two independent copies of the key |
| Access | Two caregivers only | No roles or guest accounts; a report serves everyone else |
| Repository | Public, as a portfolio project | Generated data only, never real entries |
| Time | About 5 hours a week | Three releases, each useful alone |
| Name | Clusterfeed | Cluster feeding is normal newborn behavior, and the devices form a small cluster that shares one feed of changes |
| Address | A dedicated Vercel project, planned as clusterfeed.vercel.app | Vercel serves the PWA and forwards data requests to the Axum server |

## Problem and goals

The spreadsheet records the right data, but its platform causes the failures that matter most at 3 AM.

### Problem

- Google Sheets drops edit events when two taps land close together, so a save can fail silently.
- Formulas do not recalculate while the sheet is closed, so a countdown can show an old value.
- The sheet stores a time without its date, so a corrected start time once produced a feed of 66,794,449 minutes.
- Every phone tap needs a network round trip, and the sheet cannot send a reminder.

### Goals

- Log any entry in three taps or fewer, with one hand and without a network.
- Show the last feed, the next feed window, and the last 24 hours on the first screen.
- Give two caregivers the same data, including a timer that one starts and the other stops.
- Keep every calculation identical to the current sheet, because the pediatric report depends on it.
- Write the application in Rust for iPhone (PWA), Windows, and macOS from one codebase. One small JavaScript file starts the service worker, because browsers accept only a script there.

### Non-goals

- Medical advice, growth percentiles, or sleep predictions.
- Guest access, a store release, or more than one household. The design permits all three later.
- Sleep, medication, temperature, and photo tracking.

### Success measures

| Measure | Target |
| --- | --- |
| Confirmed entries lost in a 14-day parallel run | 0 |
| Tap to visible confirmation, offline, on the older of the two phones | 100 ms or less at the 95th percentile |
| Entry visible on the second device, both online | 5 s or less at the 95th percentile |
| Daily totals that differ from the spreadsheet | 0 |
| Cold start to a usable log screen | 1.5 s or less |

## Functional scope

Release 1 covers daily logging, shared timers, and reminders; Release 2 adds totals and reports and completes the replacement of every tab.

| Area | Create | Read | Update | Delete | Source tab |
| --- | --- | --- | --- | --- | --- |
| Feed (breast or bottle) | Timer, late start, or manual form | History by day | Any field, with an audit record | Soft delete with undo | Quick Log, Feeds |
| Pumping | Timer per side, or amounts only | History by day | Any field | Soft delete with undo | Quick Log, Pumping |
| Diaper | One tap per type, optional color | History by day | Any field | Soft delete with undo | Quick Log, Diapers |
| Growth | Weight, length, head circumference | Latest value and curve | Any field | Soft delete with undo | Growth |
| Timer | Start on either device | Live on both devices | Pause, switch side, correct the start | Discard | Quick Log |
| Settings | Seeded defaults | Settings screen | Feed window, limits, units, clock | Not applicable | Settings |
| Totals and report | Derived | Today, 24 h, average day, trends, PDF | Not applicable | Not applicable | Daily, Report, Trends |

### Behavior that the sheet taught

- **An entry can lack a time.** A caregiver may know only that a diaper happened today. The entry counts toward its date, and no screen shows a made-up time.
- **An end time can be an estimate.** The entry carries an estimate flag that the history and the report show.
- **A forgotten timer is common.** After 90 minutes the application asks for the real end and does not guess one.
- **A top-up belongs to its feed.** A start within 30 minutes of the previous start does not raise the feed count.
- **Partial days distort averages.** Averages use full days only.
- **A bare 12-hour time is ambiguous.** The time picker always states AM or PM, and the confirmation repeats it.

## Architecture

Each device works alone and merges changes later, because a feed at 3 AM cannot wait for a network.

*Diagram: Every device holds a full copy; the relay only passes encrypted changes (crate architecture and data path · 7 crates, 1 relay)*

One device: iPhone PWA now, Tauri desktop app later\
tracker-ui · Leptos screens and components; holds no rules and no SQL\
tracker-app · Use cases: save feed, stop timer, undo, build report\
tracker-platform · Key store, push\
tracker-domain · Entry types, time model, · every calculation rule\
tracker-store · IndexedDB in the PWA, · SQLite in the Tauri app\
tracker-sync · Clock, merge, encryption, · push and pull client\
tracker-server · Own Axum server: stores · changes it cannot read\
The other device · Same crates, own local copy, · merges the same changes\
encrypted changes, both ways\
HTTPS through Vercel

Dependencies point inward: `tracker-domain` depends on no other crate, and only `tracker-ui` knows Leptos.

### Repository layout

One monorepo holds every target, so one pull request can change the interface, the server, and their shared rules together. Story S1 creates this structure with working boilerplate.

```text
clusterfeed/
├── apps/
│   ├── web/              Leptos PWA: Trunk, manifest, icons, service worker
│   ├── server/           tracker-server: Axum, settings, logs, migrations
│   └── native/           Tauri 2: Windows, macOS, and the iOS target
├── crates/
│   ├── tracker-domain/   entry types, time model, calculation rules
│   ├── tracker-app/      use cases
│   ├── tracker-store/    storage interface and adapters
│   ├── tracker-sync/     clock, merge, encryption, sync client
│   ├── tracker-ui/       Leptos screens and components
│   └── tracker-platform/ key store and notifications
├── tools/
│   └── import/           tracker-import: spreadsheet import
├── xtask/                one command per developer job
├── deploy/               systemd unit, server installation script
├── fixtures/             generated test data only
├── docs/adr/             decision records
├── .github/              CI workflows and templates
└── vercel.json           PWA hosting and the /api forward
```

The iOS target exists from the first story as boilerplate and runs in the simulator. The PWA remains the iPhone application until story S17 decides about a signed iOS version.

### Framework choice (ADR-0001)

Leptos with Tauri 2 is the best fit because Trunk compiles one static WebAssembly build that serves as the PWA now and as the Tauri interface later.

| Option | PWA | Path to Tauri | Verdict |
| --- | --- | --- | --- |
| [Leptos 0.8](https://github.com/leptos-rs/leptos/releases) | Static WebAssembly build | [Tauri publishes a Leptos guide](https://v2.tauri.app/start/frontend/leptos/), written for version 0.6 | **Choose**; story S1 checks the version gap |
| [Dioxus 0.7](https://github.com/DioxusLabs/dioxus/releases) | WebAssembly build | Brings its own desktop shell, so Tauri adds a second one | **Fallback** if gate G0 fails |
| [Slint](https://docs.slint.dev/latest/docs/slint/guide/platforms/mobile/ios/) | Draws its own controls on a canvas | None; it replaces Tauri | Reject: conflicts with the Tauri goal |

A native iOS build through Tauri stays possible, but [signing it requires the paid Apple program](https://v2.tauri.app/distribute/sign/ios/) at 99 USD a year. The PWA therefore remains the iPhone application until that fee makes sense.

### Other decisions to record

| ADR | Decision | Reason |
| --- | --- | --- |
| 0002 | One storage interface: IndexedDB in the PWA, SQLite in the Tauri application | Persistent SQLite in a browser [needs extra machinery](https://docs.rs/sqlite-wasm-rs/latest/sqlite_wasm_rs/), and all calculations run in Rust, so the PWA does not need SQL |
| 0003 | Own change log and own Axum server | Full control, and the merge rules stay visible and testable |
| 0004 | Merge per field, newest change wins, ordered by a hybrid logical clock | Two caregivers seldom edit the same field, and the clock orders changes when device clocks differ |
| 0005 | End-to-end encryption with one household key | The server then holds no readable data about a child |
| 0006 | Store an instant, a time zone, and a precision for every time | The spreadsheet failures came from times without dates |
| 0007 | PWA for iPhone, Tauri for the desktop | The PWA needs no Apple membership, and updates reach both phones without a reinstall |
| 0008 | A replaceable server on a free US virtual machine | Every device keeps the full change log, so a new, empty server refills from the devices |

### Free US hosting compared (ADR-0008)

| Host | Free allowance | Main doubt | Verdict |
| --- | --- | --- | --- |
| [Oracle Cloud Always Free](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm) | Up to two small VMs with one public IP address each, 200 GB of storage, and 10 TB of outbound data a month | Oracle may reclaim a VM that stays idle for 7 days, and a two-person server is nearly idle | **Choose**, with a one-command rebuild |
| [Google Cloud e2-micro](https://docs.cloud.google.com/free/docs/free-cloud-features) | One VM, 30 GB of disk, and 1 GB of outbound data a month | [Google’s price list](https://cloud.google.com/vpc/network-pricing) charges 0.005 USD an hour for the public IP address after the first hour, about 3.65 USD a month | **Fallback** |
| [Render](https://render.com/docs/free) | 750 hours a month | Sleeps after 15 minutes and keeps no disk, so reminders would fail | Reject |

- Vercel hosts the static PWA on its [free Hobby plan](https://vercel.com/docs/plans/hobby). CI builds the WebAssembly files and uploads the result.
- Vercel [forwards every `/api` request](https://vercel.com/docs/rewrites) to the Axum server, so the browser sees one address and needs no cross-origin rules.
- The server accepts only requests that carry a secret header from Vercel. That hop also uses HTTPS, so the machine needs a host name and an automatic certificate, although users never see that name.
- Each open device asks for new changes every few seconds. This plan avoids WebSockets, because Vercel’s page about forwarding does not mention them.
- The server disables caching on every response, because Vercel otherwise honors cache headers from the server.
- **The address must stay fixed after Release 1 starts.** A browser binds stored data, the installed icon, and push subscriptions to the address, so a change forces both phones to install and pair again.
- Choose a US home region when the Oracle account is created, because Always Free machines run only in the home region.
- The server is one static Axum binary with one SQLite file, managed by systemd. A script installs it on any Linux machine.
- An external check reports an outage by email within 10 minutes.

## Domain model

The type system makes the spreadsheet’s worst errors impossible: an entry always has a date, and a duration can exist only between two full instants.

```rust
/// When something happened, and how well the caregiver knows it.
pub enum Occurrence {
    At { instant: Timestamp, zone: TimeZone, precision: Precision },
    OnDay(Date),
}

pub enum Precision { Exact, Estimated }

pub enum End { Known(Occurrence), Unknown }

pub enum Entry {
    BreastFeed { start: Occurrence, end: End, left: Minutes, right: Minutes },
    BottleFeed { start: Occurrence, end: End, amount: Milliliters, milk: Milk },
    Pumping { start: Occurrence, end: End, left: Milliliters, right: Milliliters },
    Diaper { changed: Occurrence, contents: DiaperContents, color: Option<StoolColor> },
    Measurement { taken: Occurrence, kind: MeasurementKind },
}
```

### Storage schema

- `entries` holds the merged, current state, and every screen reads from it. The SQL below defines the desktop adapter; the PWA adapter stores the same records in IndexedDB.
- `changes` holds the append-only log that sync sends and that the edit history shows.
- A delete sets `deleted_at`. No code path removes a row, so undo always works.

```sql
CREATE TABLE entries (
  id            BLOB PRIMARY KEY,            -- UUIDv7
  kind          TEXT NOT NULL CHECK (kind IN ('breast','bottle','pumping','diaper','measurement')),
  local_date    TEXT NOT NULL,               -- day of the start in the entry's own zone
  started_at    INTEGER,                     -- UTC milliseconds; NULL when only the day is known
  ended_at      INTEGER,
  time_zone     TEXT NOT NULL,
  is_estimated  INTEGER NOT NULL DEFAULT 0,
  payload       TEXT NOT NULL,               -- JSON fields of the kind, with a schema version
  logged_by     BLOB NOT NULL REFERENCES caregivers(id),
  note          TEXT NOT NULL DEFAULT '',
  deleted_at    INTEGER,
  CHECK (ended_at IS NULL OR started_at IS NOT NULL),
  CHECK (ended_at IS NULL OR ended_at >= started_at)
) STRICT;

CREATE TABLE changes (
  id          BLOB PRIMARY KEY,
  entity_id   BLOB NOT NULL,
  field       TEXT NOT NULL,
  value       TEXT NOT NULL,
  clock       TEXT NOT NULL,                 -- hybrid logical clock, sorts as text
  device_id   BLOB NOT NULL,
  server_seq  INTEGER                        -- NULL until the relay confirms the change
) STRICT;
```

The tables `timers`, `caregivers`, `settings`, and `sync_state` follow the same pattern.

### Calculation rules

These rules define correct behavior, and each one becomes a named test. The numbers are settings with the defaults shown.

| Rule | Definition |
| --- | --- |
| Day of an entry | The local date of its start, even when it ends after midnight |
| Gap | Start minus the previous feed entry’s start; equal starts give 0 |
| New feed | 1 when the gap exceeds 30 min or no earlier feed exists; otherwise 0 |
| Feeds per day | Sum of the new-feed flags |
| Duration | Breast: left plus right minutes. Bottle and pumping: end minus start. Unknown end: no duration |
| Next feed window | Last start plus 2 h to last start plus 3 h |
| Bottle without pump | No pumping start and no breastfeed start within 60 min on either side |
| Wet and dirty diapers | A diaper with both contents counts once in each total |
| Full day | After the first tracked day, before today, and with at least one feed |
| Average day | Mean over full days in the period; no value when no full day exists |
| Last 24 hours | Starts from 24 h ago up to now. An entry without a time counts on its day only |
| Growth rate | Weight difference divided by days between the last two weights |
| Forgotten timer | Running for more than 90 min: the application asks for the end |
| Pause | A pause longer than 30 min ends the session at the pause |
| Late entry | The application asks for confirmation when a start is more than 12 h old |

## Quality, security, and privacy requirements

The application stores health-related data about a child, so it collects the minimum and sends nothing readable off the device.

### Reliability and usability

- A save commits to device storage before the screen confirms it. The confirmation names the entry, the time, and AM or PM.
- A crash or a force quit never loses a running timer, because the timer is a stored start and not a counter in memory.
- Every action target measures at least 44 by 44 points, and the log screen works in the dark with one thumb.
- VoiceOver reads every control, and the layout holds at the largest Dynamic Type size.
- The interface uses the Ayu Mirage palette, and text always accompanies a color that carries meaning.

### Security and privacy

- The client encrypts each change with XChaCha20-Poly1305 under a household key.
- The desktop application keeps the key in Windows Credential Manager or the macOS Keychain. The PWA keeps it in its own origin storage, which the iPhone passcode protects.
- The relay stores a household ID, a device ID, a sequence number, a receipt time, reminder times, and ciphertext.
- The PWA loads no third-party script, and a strict Content Security Policy enforces that.
- A caregiver can revoke a device. Revocation rotates the household key.
- Logs contain IDs and error codes, never entry contents. The application contains no analytics.
- Data use inside one household falls outside the GDPR ([Article 2(2)(c)](https://gdpr-info.eu/art-2-gdpr/)). A release to other households needs a new legal review.

### How end-to-end encryption works here

Only the caregivers’ devices can read an entry, because only they hold the key; the relay passes sealed envelopes.

1. The first device creates a random 256-bit household key and shows it as a recovery code. The household prints the code or stores it in a password manager.
2. The second device reads the key from the first device’s screen, as a QR code or as typed text. The key never travels through the relay.
3. Before a change leaves a device, the device encrypts it with the key and a new random nonce. The method also adds a seal that reveals any alteration.
4. The relay assigns a sequence number and stores the envelope. It learns when a change arrived and how large it is, but not what it says.
5. The other device downloads the envelope, checks the seal, decrypts the change, and merges it.

**What it does not protect**

- **An unlocked phone.** Anyone who can open the application can read the entries.
- **A malicious update.** A PWA loads its code from the host, so a compromised host account could deliver code that leaks the key. A strong password, a second factor, and signed deployments reduce this risk. The desktop application does not load its code this way.
- **A lost key.** Nobody can recover the data without a paired device or the recovery code.

### Public repository rules

- The repository contains generated data only. Real exports, keys, household IDs, and server addresses never enter a commit, a screenshot, or an issue.
- CI scans every pull request for secrets, and `.gitignore` excludes the import and export folders.
- A threat model, the ADRs, and the gate evidence stay public, because they show the engineering decisions.
- The README links to a demo with generated data.
- The code uses the MIT and Apache-2.0 licenses, the common pair for Rust projects.
- GitHub runs [standard Linux, Windows, and macOS builds free of charge for public repositories](https://docs.github.com/en/billing/concepts/product-billing/github-actions).

### Code standards

- The repository pins the toolchain in `rust-toolchain.toml` and declares `rust-version` for each crate.
- CI runs `cargo fmt --check`, `cargo clippy -- -D warnings`, `cargo nextest run`, and `cargo deny check` on every pull request.
- Every crate except `tracker-platform` declares `#![forbid(unsafe_code)]`.
- Library crates return typed errors. No production path calls `unwrap` or `expect`.
- Commits follow Conventional Commits with a first line of 50 characters or fewer.

## Coding agents

Agents plan, build, and review each story in separate sessions, and the owner keeps every decision and every Git operation. The system adapts [technical-tts](https://github.com/rsstdd/technical-tts) and the principles in [Agentic engineering](https://rsstdd.com/blog/agentic-engineering).

*Diagram: Agents plan, build, and review; the owner approves and commits (agent workflow for one story · 7 steps, 3 owner decisions)*

2 Plan · issue-plan · writes no code\
3 Review plan · issue-plan-review · new session\
5 Implement · issue-implement · failing test first\
6 Review work · issue-implement-review · new session\
1 Ready the issue · criteria need no · further decision\
4 Approve plan · last cheap moment · to change direction\
7 Test, commit · real phone, then all · Git operations\
findings go back\
Blue: the owner decides. White: an agent works.

Each review session derives the criteria from the issue again before it reads the plan or the code, because a review that starts from the work tends to agree with it.

### Files that instruct agents

| File | Purpose | From technical-tts |
| --- | --- | --- |
| `CLAUDE.md` | What must load first: required skills, conflict order, and non-negotiable rules. It stays under 60 lines. | Adapt |
| `AGENTS.md` | One-sentence description, operating rules, limits of autonomy, invariants, routing table, and commands | Adapt |
| `apps/*/AGENTS.md`, `crates/AGENTS.md` | Rules for one target only | Write new |
| `PRINCIPLES.md` | Engineering principles, each with the check that enforces it | Shorten |
| `docs/adr/` | Accepted decisions; a proposed ADR authorizes nothing | Same method |
| `.claude/skills/` | Standards and workflow steps, listed below | Adapt |
| `docs/evidence/` | One record per gate | Simplify |

**Conflict order:** newest accepted ADR, then this brief, the backlog, `AGENTS.md`, the nested `AGENTS.md`, `PRINCIPLES.md`, and the skills. An agent reports a conflict and never resolves it silently.

### Skills

| Skill | Loads when | Change for Clusterfeed |
| --- | --- | --- |
| `clean-code`, `ponytail` | Any code | S1 is the one approved exception to the rule against scaffolding |
| `rust-review`, `rust-comment`, `rust-testing` | Any Rust | Replace the audio examples with examples from this repository |
| `rust-production` | Storage, server, or a published format | Cover SQLite, IndexedDB, and the sync protocol |
| `leptos-pwa` | Interface code | New: accessibility, iPhone limits, offline start, palette, touch targets |
| `private-data` | Encryption, sync, push, logs, or import | New: where a secret or an entry may never appear |
| `issue-plan`, `issue-plan-review` | The owner calls it | Read the criteria from this backlog |
| `issue-implement`, `issue-implement-review` | The owner calls it | Use the commands and checks of this repository |
| `commit-plan` | The owner calls it | Keep: it proposes commits and runs none |

### Limits of autonomy

- **An agent may** read everything, edit files inside the story, and run builds, tests, and lints without a question.
- **An agent asks first** before it adds a dependency, changes a published format or an ADR, deploys, deletes data, or leaves the scope of the story.
- **An agent never** commits, pushes, merges, or opens a pull request, and never adds an author trailer to a commit message.
- **An agent never** weakens encryption, validation, or a test to make a check pass.
- **An agent never** reads the real exports, the recovery code, or production settings. Its working copy contains generated data only.
- **An agent stops** when a criterion is ambiguous, two sources conflict, a required check cannot run, or the same check fails three times.

### Definition of done for agent work

- Each criterion has a status of Satisfied, Partially satisfied, Violated, or Unverified, with evidence. A check that did not run counts as Unverified.
- Each new test rejects a named wrong implementation, and the report names it.
- The report lists each anomaly as fixed, already present, out of scope, or blocked.
- Findings carry the severity Blocking, Major, Minor, or Clippy. One violated criterion means that the work is not ready to merge.
- Somebody used the change in a real browser or on a real phone. Reading the diff does not count.

### Changes that the owner reads line by line

A report from an agent never replaces this review.

| Area | Reason |
| --- | --- |
| Keys, encryption, pairing, and recovery | An error exposes or destroys all entries |
| Merge rules and storage upgrades | An error loses entries silently |
| Server access, the secret header, and push | These paths face the public internet |
| Logs, fixtures, and import | The repository is public |
| Calculation rules | Caregivers and a pediatrician rely on the numbers |

### Lighter evidence than technical-tts

Clusterfeed keeps one evidence record per gate, five in total. It omits checksum-pinned records, reconciliation records, and interface-change records for unpublished formats, because this project has one owner and 5 hours a week. The rule that a proposed record grants nothing still applies.

### Start of each session

1. Work on one story in a clean Git worktree, so that a review compares only that story.
2. Name the issue and the skill, for example `/issue-plan 12`.
3. Point the agent to the best existing example in the repository.
4. State the quality requirements that the issue does not mention, because an agent does not enforce unstated ones.
5. Record each non-obvious decision in an ADR, a comment, or a commit message, and never only in the conversation.

## Delivery plan: replace the spreadsheet with a Rust application

**Outcome:** two caregivers log every feed, pumping session, diaper, and measurement from an iPhone, a Windows computer, or a Mac, offline, with totals identical to the spreadsheet.

**The project is done when** all five gates pass, the parallel run ends with zero lost entries, and the spreadsheet becomes read-only.

*Diagram: Both caregivers use the PWA before any report or desktop work starts (releases, milestones, and gates · 5 milestones, 18 stories)*

Release 1: PWA · about 21 weeks\
Release 2: reports · about 9 weeks\
Release 3: native · about 5 weeks\
M0 Foundation · S1, S18, and S2 · PWA on both phones\
M1 Daily logging · S3 to S5 · 10 tasks offline\
M2 Two people · S6 to S8 · No lost entry, 7 days\
M3 Reports replace the spreadsheet · S9 to S13 · 14 days with identical totals\
M4 Tauri for Windows and macOS · S14 to S17 · Passes every PWA test, agrees with both phones for 7 days

The estimate assumes 5 hours a week and these upper limits: S up to 5 hours, M up to 10, and L up to 20. All 18 stories take 176 hours, or about 35 weeks. The first two milestones test these sizes, and the plan changes if they prove wrong.

A gate blocks the next milestone until recorded evidence proves its result.

Each milestone is one epic: M0 is E1, and M4 is E5. All criteria and tasks: Backlog

### Release 1: PWA in daily use, about 21 weeks

#### M0: Foundation

| Story | Acceptance criteria | Size | Needs |
| --- | --- | --- | --- |
| **S1** Monorepo and complete boilerplate | The web, server, Windows, macOS, and iOS simulator targets build from one repository, locally and in CI. One command starts the page and the server, and the page shows the server version. Every package has a passing test. CI rejects format, lint, test, license, dependency, and secret errors. Deployment files exist. The story adds no feature code. | L | None |
| **S18** Coding agent system | A new agent session follows the rules, the skills, and the conflict order without a prompt. CI rejects a dead path or command in the agent files. A trial agent refuses to commit, to read a private export, and to weaken a test. One small issue passes through the full workflow. | M | S1 |
| **S2** Walking skeleton | One Leptos screen saves an entry in flight mode and shows it after a restart, in the installed PWA on both iPhones. Vercel serves the PWA at its final address and forwards requests to the Axum server on the US machine, which sends a push to a closed PWA. ADR-0001 to ADR-0008 record the results. | M | S1, S18 |

**Gate G0:** on the older iPhone, the PWA starts offline in 1.5 s or less, the push arrives, and the keyboard never covers an input. If Leptos causes a failure, repeat S2 with Dioxus.

#### M1: Daily logging

| Story | Acceptance criteria | Size | Needs |
| --- | --- | --- | --- |
| **S3** Time model and daily rules | An entry without a date does not compile. Tests cover midnight, both daylight-saving changes, and a zone change. Every rule for gaps, new feeds, durations, and the feed window has a named test. | M | S1 |
| **S4** Device storage and change log | Create, read, update, soft delete, and restore pass for every kind. A simulated crash during a write leaves no partial entry. A schema change keeps existing entries. | M | S3 |
| **S5** Log screen and timers | Feeds, pumping, diapers, and growth each have a one-hand form. Breast and pump timers run per side and survive a force quit. A caregiver can correct a start, edit an entry, and undo the last action. The first screen shows the last feed, the next window, and the last 24 h. | L | S2, S4 |

**Gate G1:** both caregivers complete ten scripted tasks in flight mode without help, and every entry is correct.

#### M2: Two caregivers

| Story | Acceptance criteria | Size | Needs |
| --- | --- | --- | --- |
| **S6** Server and merge | Any order, duplicate, or replay of the same changes gives the same state. Edits to different fields of one entry both survive. Either phone can stop a timer that the other started. A new, empty server refills from the phones. | M | S2, S5 |
| **S7** Pairing and encryption | The second phone joins with a typed or scanned code inside the installed PWA. The server database contains no readable entry field. The recovery code restores all entries to a clean device. | M | S6 |
| **S8** Reminders for both caregivers | Each phone receives a push at the start and at the end of the feed window. A new feed on either phone reschedules the reminders on both. The server learns only the times. Each caregiver can pause reminders. | S | S6, S7 |

**Gate G2:** a randomized test runs 10,000 changes on two devices with network loss, and both devices agree. Both caregivers then log for 7 days in both tools without a lost entry.

### Release 2: Reports, about 9 weeks

#### M3: Reports replace the spreadsheet

| Story | Acceptance criteria | Size | Needs |
| --- | --- | --- | --- |
| **S9** Spreadsheet import | The command imports the CSV exports, keeps untimed entries, and reports each rejected row with its reason. A second run creates no duplicate. | M | S5 |
| **S10** Totals and trends | One screen compares the last 24 h, today, yesterday, and the average day. Incomplete days carry a label. The generated data set matches the spreadsheet in every daily column. A public demo shows generated data and never contacts the server. | M | S5 |
| **S11** Pediatric report | A caregiver selects a period and shares one printable page and a CSV. Estimated and untimed entries carry a mark. | M | S10 |
| **S12** Backup and restore drill | A device exports an encrypted backup file. A written drill restores it to a clean phone and to a new server. | S | S7 |
| **S13** Parallel run and cutover | Both tools run for 14 days, and a daily comparison reports each difference. A final import runs, and the spreadsheet becomes read-only. | M | S8, S9, S11, S12 |

**Gate G3:** 14 consecutive days show zero lost entries and zero unexplained differences. One difference is deliberate: the spreadsheet places an untimed diaper at midnight, so its last-24-hour count can include one that the application counts by day only.

### Release 3: Native applications, about 5 weeks

#### M4: Tauri

| Story | Acceptance criteria | Size | Needs |
| --- | --- | --- | --- |
| **S14** Desktop storage and pairing | The desktop application passes the same storage test suite as the PWA. It pairs as a third device and works offline. The operating system’s credential store holds the key. | M | S7 |
| **S15** Windows and macOS builds | A tagged commit builds both installers in CI. The release page explains the warning that unsigned applications show at the first start. | M | S14 |
| **S16** Desktop features | A tray or menu bar icon shows the time since the last feed. Native notifications replace web push on the desktop. | S | S8, S14 |
| **S17** iOS decision | A Tauri build runs on one iPhone through a free Apple account. An ADR compares its benefits with the yearly fee. | S | S14 |

**Gate G4:** the desktop application passes every PWA test and stays in agreement with both phones for 7 days.

### Deferred to a later epic

- Signed iOS application with a Home Screen widget, Live Activity, or Apple Watch support
- Quiet hours and night shifts for reminders, and reminders for pumping
- Sleep, medication, and temperature tracking
- Guest access, German reports, tested Android support, and a second child

## Test and migration strategy

The spreadsheet acts as the test oracle: the application is correct when it reproduces the spreadsheet’s numbers from the same entries.

### Tests

| Level | Scope | Method |
| --- | --- | --- |
| Unit | Each calculation rule and time conversion | Table-driven tests with one assertion per case |
| Golden | Daily columns and averages | A generated set of 60 feeds, 21 pumping sessions, and 33 diapers with known totals |
| Property | Merge and gap logic | `proptest` over random orders, duplicates, and clock errors |
| Integration | Store, migrations, relay, and import | Temporary SQLite files, a headless browser for IndexedDB, and a local relay |
| End to end | Ten caregiver tasks | A scripted checklist on both devices, in flight mode and online |

### Regression cases from real use

- Two taps within one second both count.
- A bottle that starts at 11:55 PM and ends after midnight belongs to the first day.
- A start time that a caregiver types into a running timer keeps the correct date.
- A timer from yesterday never merges into a session today.
- Two entries with the same start produce a gap of 0 and one feed.
- An undo after an edit restores the edited state and does not delete the entry.

### Migration

1. Freeze the column layout of the spreadsheet.
2. Export Feeds, Pumping, Diapers, and Growth as CSV, and run the import in dry-run mode.
3. Correct each rejected row in the spreadsheet, then import again.
4. Run both tools for 14 days, and compare the daily totals each morning.
5. Run the final import, make the spreadsheet read-only, and keep it as an archive.

**Rollback:** the application exports the same CSV layout at any time, so the spreadsheet can resume service on the same day.

## Risks and open questions

The largest risk is effort and not technology: the spreadsheet works today, and new parents have little spare time.

| Risk | Likelihood | Impact | Response |
| --- | --- | --- | --- |
| Available time runs out | High | Medium | Three releases that each stand alone; the spreadsheet stays in service |
| The need changes before Release 1 ships | High | Medium | Release 1 contains only daily logging, sharing, and reminders; review the scope at each gate |
| Oracle reclaims the idle server | High | Low | One-command rebuild, refill from the devices, and an outage alert |
| A real entry or a key reaches the public repository | Low | High | Secret scan, ignored data folders, and generated test data only |
| iOS deletes the PWA’s stored data | Low | High | Home Screen installation, persistent storage, and restore with the recovery code |
| A push arrives late or not at all | Medium | Medium | The log screen always shows the feed window; reminders only support it |
| Leptos and Tauri versions do not fit together | Medium | Medium | Story S1 builds both together; Dioxus is the fallback |
| The household loses the encryption key | Low | High | One copy in the password manager and one on paper |

### Platform facts behind the plan

- Web push works on iOS 16.4 or later, only after installation to the Home Screen, and needs no Apple membership ([WebKit](https://webkit.org/blog/13878/web-push-for-web-apps-on-ios-and-ipados/)).
- Safari deletes a site’s stored data after 7 days of Safari use without a visit. An installed web app keeps its own count, and WebKit does not expect to delete its data ([WebKit](https://webkit.org/blog/10218/full-third-party-cookie-blocking-and-more/)).
- Installation to the Home Screen counts in favor of a request for persistent storage ([WebKit](https://webkit.org/blog/14403/updates-to-storage-policy/)).
- A web page cannot schedule a notification for later on an iPhone, so the relay must send each reminder at its time.
- A free Apple account would limit a native build to 7 days ([Apple](https://developer.apple.com/support/compare-memberships/)), which supports the choice of a PWA.

### Before story S1

- [ ] Create the public GitHub repository `clusterfeed`
- [ ] Create the Vercel project and claim `clusterfeed.vercel.app`
- [ ] Create the Oracle Cloud account with a US home region
- [ ] Choose a host name for the server
- [ ] Prepare Windows with the Microsoft C++ Build Tools, and the Mac with full Xcode and CocoaPods ([Tauri prerequisites](https://v2.tauri.app/start/prerequisites/))

## Sources

- Interface: [Leptos releases](https://github.com/leptos-rs/leptos/releases), [Tauri guide for Leptos](https://v2.tauri.app/start/frontend/leptos/), [Tauri iOS signing](https://v2.tauri.app/distribute/sign/ios/), [Dioxus releases](https://github.com/DioxusLabs/dioxus/releases), and [Slint iOS guide](https://docs.slint.dev/latest/docs/slint/guide/platforms/mobile/ios/)
- WebKit: [web push](https://webkit.org/blog/13878/web-push-for-web-apps-on-ios-and-ipados/), [7-day storage rule](https://webkit.org/blog/10218/full-third-party-cookie-blocking-and-more/), and [storage policy](https://webkit.org/blog/14403/updates-to-storage-policy/)
- Hosting: [Oracle Always Free](https://docs.oracle.com/en-us/iaas/Content/FreeTier/freetier_topic-Always_Free_Resources.htm), [Google Cloud free tier](https://docs.cloud.google.com/free/docs/free-cloud-features), [Google network prices](https://cloud.google.com/vpc/network-pricing), and [Render free tier](https://render.com/docs/free)
- Vercel: [Hobby plan](https://vercel.com/docs/plans/hobby), [rewrites](https://vercel.com/docs/rewrites)
- Rust libraries: [web-push](https://docs.rs/web-push/latest/web_push/) and [sqlite-wasm-rs](https://docs.rs/sqlite-wasm-rs/latest/sqlite_wasm_rs/)
- Builds, law, and membership: [GitHub Actions billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions), [GDPR Article 2](https://gdpr-info.eu/art-2-gdpr/), and [Apple membership comparison](https://developer.apple.com/support/compare-memberships/)
