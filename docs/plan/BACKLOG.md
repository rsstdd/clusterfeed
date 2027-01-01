# Clusterfeed backlog

Five epics hold 20 stories, 107 tasks, and 195 hours of work, which equals about 39 weeks at 5 hours a week. Each task fits into one session of 3.5 hours or less.

| Epic | Outcome | Stories | Hours | Gate |
| --- | --- | --- | --- | --- |
| E1 Foundation | Every target builds from one repository, agents follow one workflow, and a PWA on both iPhones saves offline and receives a push | S1, S18, S2 | 40 | G0 |
| E2 Daily logging | One phone records every entry kind without a network | S3 to S5, S19 | 47 | G1 |
| E3 Two caregivers | Both phones share encrypted entries, timers, and reminders | S6 to S8 | 31 | G2 |
| E4 Reports | Reports replace the spreadsheet | S9 to S12, S20, S13 | 50 | G3 |
| E5 Native applications | Tauri applications run on Windows and macOS | S14 to S17 | 27 | G4 |

## Working rules

- **Order:** work from top to bottom. Every story depends only on stories above it. Story numbers are names and not a sequence, so S18 comes second and S19 follows S5.
- **Ready:** a story is ready when its dependencies are closed and its acceptance criteria need no decision.
- **Done:** each criterion has a passing test or a written record, CI is green, the documentation matches the behavior, and no real entry appears in the repository.
- **Real entries:** no real entry enters the application before S7 closes, because the server could read it.
- **Source:** this file is the only source of the GitHub issues. `tools/backlog/create_issues.py` reads it, checks it, and updates the issues.
- **Halt:** stop and review the plan when a story exceeds its hours by half, or when a gate fails twice.
- **Commits:** the owner or an agent makes them, and none credits an LLM; one task produces at least one Conventional Commit that names the story, such as `feat(domain): add gap rule (S3)`.

## E1 Foundation

This epic creates the complete monorepo first and the coding agent system second. It then answers one question: can a Rust PWA on an iPhone save offline, start fast, and receive a push from a self-controlled server?

### S1 Monorepo and complete boilerplate

Size L, 20 hours. Needs: none.

As the developer, I want one repository in which the web, server, desktop, and iOS targets already build, test, and deploy, so that every later story adds only features.

**Acceptance criteria**

- AC1: on a clean clone, one documented command starts the web page and the server in WSL and on macOS, and one more opens the desktop application on Windows and macOS.
- AC2: the iOS application opens the same page in the iPhone simulator on a Mac, without an Apple account.
- AC3: in development, the page shows the server version through the local `/api` forward, in the browser and in the desktop application.
- AC4: CI builds the web, server, Windows, macOS, and iOS simulator targets, compiles the shared crates for WebAssembly, and runs unit tests, documentation tests, and one headless-browser test.
- AC5: a format, lint, test, or license error, a workspace dependency inside `tracker-domain`, and a committed test secret each fail a pull request.
- AC6: the repository contains the deployment files for Vercel and the Oracle machine, with example settings. The Vercel file reads the server address and the secret from environment variables, so neither appears in the repository.
- AC7: the story adds no feature code: no entry form, storage of entries, sync, or push.

**Tasks**

- [ ] S1-T1 (2 h) Create the Cargo workspace with all 11 packages, the pinned toolchain, the shared lint settings, `rust-version`, and one test per package. Keep `apps/native` out of the default members, so that Linux builds need no desktop libraries. Prove that the ban on unsafe code compiles in the crates that use `wasm-bindgen` or Tauri macros, or lower it to `deny` there.
- [ ] S1-T2 (2.5 h) Set up the web application: a Leptos page with Trunk, the web manifest, the icons, an empty service worker, and the Ayu Mirage color settings.
- [ ] S1-T3 (2.5 h) Set up the Axum server: health and version routes, typed settings, structured logs, SQLite migrations, clean shutdown, and one integration test.
- [ ] S1-T4 (1.5 h) Set up the Tauri application for Windows and macOS, and load the web build in it.
- [ ] S1-T5 (2 h) Add the iOS target to the Tauri application on a Mac with Xcode, and open it in the iPhone simulator.
- [ ] S1-T6 (1.5 h) Write the Vercel `routes` settings with environment variables, the systemd unit, the server installation script, and the example environment files.
- [ ] S1-T7 (2 h) Write the `xtask` commands for setup check, development, tests, lint, and builds of every target.
- [ ] S1-T8 (3 h) Write the CI workflows: format, lint, unit, documentation, and headless-browser tests on Linux, and builds for web, server, Windows, macOS, and the iOS simulator.
- [ ] S1-T9 (1 h) Add the dependency check and the secret scan, and prove that each one fails when it should.
- [ ] S1-T10 (2 h) Write the README, licenses, ADR template, and issue templates, and test the setup guide with a clean clone in WSL and on macOS.

### S18 Coding agent system

Size M, 10 hours. Needs: S1.

As the owner, I want agents to follow my rules and prove their work, so that I spend my hours on decisions and not on corrections.

**Acceptance criteria**

- AC1: a new agent session names the correct skills, the conflict order, and the forbidden actions without a prompt from the owner.
- AC2: every path and command in `CLAUDE.md`, `AGENTS.md`, and the skills exists, and CI fails when one does not.
- AC3: no skill mentions audio, voices, or another concept from technical-tts.
- AC4: the project settings block reads of private folders, a check refuses a commit or pull request that credits an LLM, and a trial agent refuses to weaken a failing test.
- AC5: one small issue passes through all seven steps of the workflow, and the record names each correction by the owner.

**Tasks**

- [ ] S18-T1 (2 h) Write `CLAUDE.md` and `AGENTS.md` with the description, rules, limits of autonomy, invariants, routing table, and commands. Block private folders in `.claude/settings.json`, and confirm that the attribution check refuses a credit to an LLM, because a written rule alone does not stop an agent.
- [ ] S18-T2 (0.5 h) Write `PRINCIPLES.md` and short nested `AGENTS.md` files for the web application, the server, the native application, and the crates.
- [ ] S18-T3 (1.5 h) Adapt the six standard skills from technical-tts, and replace their examples.
- [ ] S18-T4 (1.5 h) Write the `leptos-pwa` and `private-data` skills.
- [ ] S18-T5 (2.5 h) Adapt the four issue skills and `commit-plan` to this repository and its backlog.
- [ ] S18-T6 (1 h) Add the pull request template, the gate record template, and the CI check for paths and commands.
- [ ] S18-T7 (1 h) Run one small issue through the full workflow, test the three refusals, and correct the rules.

### S2 Walking skeleton

Size M, 10 hours. Needs: S1, S18.

As a caregiver, I want one minimal screen on my own iPhone, so that the riskiest assumptions fail early or never.

**Acceptance criteria**

- AC1: the installed PWA saves an entry in flight mode and shows it after a restart, on both iPhones.
- AC2: a push from the server arrives on both iPhones while the PWA is closed.
- AC3: the deployed server answers through the Vercel address and rejects a direct request without the secret header.
- AC4: a new version of the PWA replaces the old one after a restart, and the saved entry remains.
- AC5: the page runs under a strict Content Security Policy that permits WebAssembly and no script from another address.
- AC6: ADR-0001, 0002, 0003, 0007, and 0008 are accepted with evidence from S1 and S2. ADR-0004, 0005, and 0006 are proposed.

**Tasks**

- [ ] S2-T1 (2 h) Extend the web page so that it writes one entry to IndexedDB and lists all entries.
- [ ] S2-T2 (2 h) Complete the service worker: generate the list of application files at build time, store them for offline starts, and replace an old version safely.
- [ ] S2-T3 (2 h) Install the server on the Oracle machine as a static x86-64 binary, with a host name, an automatic certificate, and one command for later updates.
- [ ] S2-T4 (1 h) Deploy the PWA to its final Vercel address with the Content Security Policy, and activate the forward with the secret header.
- [ ] S2-T5 (1.5 h) Create the push keys, add the subscription button behind a temporary access code, and send one push from the server.
- [ ] S2-T6 (1.5 h) Measure gate G0 on both iPhones, and write the eight ADRs.

**Gate G0:** on the older iPhone, the PWA starts offline in 1.5 s or less, the push arrives, and the keyboard never covers an input.

## E2 Daily logging

One caregiver can record every feed, pumping session, diaper, and measurement on one phone, offline, with one hand. Until S7 closes, all entries are test entries.

### S3 Time model and daily rules

Size M, 10 hours. Needs: S1.

As a caregiver, I want correct times and durations in every case, so that I can trust the next feed window at 3 AM.

**Acceptance criteria**

- AC1: code that creates an entry without a date does not compile, and a compile-fail documentation test proves it.
- AC2: tests cover midnight, both daylight-saving changes, and a zone change between start and end.
- AC3: a start within 30 minutes of the previous start does not raise the feed count, and equal starts give a gap of 0.
- AC4: a timer above 90 minutes returns no end time and asks for one.
- AC5: an untimed entry counts on its day and never shows a time.
- AC6: a start more than 12 hours ago needs a confirmation.

**Tasks**

- [ ] S3-T1 (2 h) Accept ADR-0006, and define the types for occurrence, precision, end, amount, and the five entry kinds.
- [ ] S3-T2 (2 h) Convert between instant, local date, and time zone, with the daylight-saving tests. Include the time zone data in the WebAssembly build, because a browser has no system copy.
- [ ] S3-T3 (1.5 h) Implement the gap and new-feed rules.
- [ ] S3-T4 (2 h) Implement durations, the next feed window, and the last-24-hour summary.
- [ ] S3-T5 (1.5 h) Implement the timer rules: pause, side switch, 90-minute limit, and late-start confirmation.
- [ ] S3-T6 (1 h) Add property tests and load the generated data set from `fixtures/golden`.

### S4 Device storage and change log

Size L, 12 hours. Needs: S3.

As a caregiver, I want every confirmed entry to survive a crash or an update, so that I never log the same feed twice.

**Acceptance criteria**

- AC1: create, read, update, soft delete, and restore pass for every entry kind, for timers, and for settings.
- AC2: an interrupted write leaves either the whole entry or nothing.
- AC3: an entry and its change records always exist together, and each change carries a device ID and a clock value.
- AC4: a schema upgrade keeps all entries from the previous version.
- AC5: clock values keep their order when the device clock moves backward.

**Tasks**

- [ ] S4-T1 (2 h) Accept ADR-0004, define the storage interface, and write one test suite that every adapter must pass in a browser and on a desktop.
- [ ] S4-T2 (2 h) Implement the device ID and the hybrid logical clock in `tracker-domain`.
- [ ] S4-T3 (3 h) Write the IndexedDB adapter, and save an entry with its change records in one transaction.
- [ ] S4-T4 (2 h) Implement soft delete, restore, and undo on top of the change log.
- [ ] S4-T5 (1.5 h) Add the schema version and a tested upgrade path.
- [ ] S4-T6 (1.5 h) Request persistent storage, and test an interrupted write in a headless browser.

### S5 Log screen and timers

Size L, 17 hours. Needs: S2, S4.

As a caregiver with a baby on one arm, I want to log any event in a few taps, so that logging never delays care.

**Acceptance criteria**

- AC1: from the first screen, a diaper and a bottle with the last-used amount each take three taps or fewer.
- AC2: the first screen shows the last feed, the next feed window, and the last 24 hours without scrolling.
- AC3: a running timer survives a force quit and shows the correct time after a restart.
- AC4: a caregiver can correct a start time and undo the last save.
- AC5: every confirmation names the entry, the time, and AM or PM.
- AC6: VoiceOver reads every control, and each target measures at least 44 by 44 points.

**Tasks**

- [ ] S5-T1 (2 h) Build the page frame, the navigation, and the Ayu Mirage color and type settings.
- [ ] S5-T2 (2 h) Build the header with the last feed, the next window, and the last 24 hours.
- [ ] S5-T3 (2 h) Build the bottle form with amount, milk type, and optional start time.
- [ ] S5-T4 (3.5 h) Build the breast timers with pause, side switch, and the 90-minute question.
- [ ] S5-T5 (2 h) Build the pumping timers and the amounts-only form.
- [ ] S5-T6 (2 h) Build the diaper and growth forms, including an entry without a time.
- [ ] S5-T7 (2 h) Build the time picker that always shows AM or PM, and connect it to running timers and the late-start confirmation.
- [ ] S5-T8 (1.5 h) Test VoiceOver, the largest text size, dark surroundings, and one-hand reach.

### S19 History, editing, and settings

Size M, 8 hours. Needs: S5.

As a caregiver, I want to correct any entry and adjust the rules, so that one wrong tap or a new feeding rhythm does not spoil the record.

**Acceptance criteria**

- AC1: the history lists each day, and a caregiver can edit every field, add a note, and mark an end time as estimated.
- AC2: a caregiver can undo the last edit or delete, and an undo after an edit restores the version before that edit.
- AC3: each entry shows who changed what, and when.
- AC4: the settings screen changes the caregiver name, the feed window, the timer limits, the units, and the clock format.

**Tasks**

- [ ] S19-T1 (3 h) Build the history by day with edit, delete, undo, notes, and the estimate mark.
- [ ] S19-T2 (1 h) Show the change record of an entry.
- [ ] S19-T3 (2 h) Build the settings screen, and connect each setting to the rules from S3.
- [ ] S19-T4 (2 h) Write the ten scripted tasks, run gate G1 with both caregivers, and record each hesitation as an issue.

**Gate G1:** both caregivers complete ten scripted tasks in flight mode without help, and every entry is correct.

## E3 Two caregivers

Both phones show the same entries and timers, the server cannot read them, and both caregivers receive feed reminders. This epic completes Release 1.

### S6 Server access and merge

Size L, 14 hours. Needs: S2, S19.

As a caregiver, I want to see what the other caregiver logged, so that we never feed twice or miss a feed.

This story uses generated entries only, because encryption arrives in S7.

**Acceptance criteria**

- AC1: any order, duplicate, or replay of the same changes produces the same state.
- AC2: edits to different fields of one entry both survive.
- AC3: either phone can stop a timer that the other started.
- AC4: an entry appears on the second open phone within 5 s when both phones are online.
- AC5: a new, empty server refills from the phones without a lost entry, although its sequence numbers start again.
- AC6: the screen shows the count of unsent changes, and a save never waits for the network.
- AC7: the server registers a device only with a one-time code from its owner, and rejects every request without a valid device token.
- AC8: the server stores the content of a change as opaque bytes and never reads it.

**Tasks**

- [ ] S6-T1 (1.5 h) Implement the merge per field with the clock from S4.
- [ ] S6-T2 (1.5 h) Add property tests for random order, duplicates, replays, and clock errors.
- [ ] S6-T3 (2.5 h) Add households, one-time registration codes, device tokens, and limits for request size and rate.
- [ ] S6-T4 (2.5 h) Add server routes that accept and return changes by sequence number, ignore repeated uploads, and report a server ID that changes with every new installation.
- [ ] S6-T5 (3 h) Build the sync client: upload immediately after a save, retry with increasing delays, check every 3 s while visible and once a minute while hidden, and show the status.
- [ ] S6-T6 (1.5 h) Share timers as synchronized records, and test the refill of an empty server.
- [ ] S6-T7 (1.5 h) Write the test of gate G2 with 10,000 random changes on two simulated devices with network loss.

### S7 Pairing and encryption

Size M, 10 hours. Needs: S6.

As a parent, I want the server to hold nothing readable, so that a leak reveals nothing about my child.

Real entries may enter the application only after this story closes.

**Acceptance criteria**

- AC1: a search of the server database for known test entries finds nothing.
- AC2: a changed or misplaced encrypted record fails to open, and the application reports it.
- AC3: the second phone joins with a typed code inside the installed PWA, and a camera scan also works.
- AC4: the recovery code and a one-time code from the server owner restore all entries to a clean phone.
- AC5: the server rejects a revoked device.
- AC6: each encrypted record names the key that sealed it, so that S20 can change the key later.

**Tasks**

- [ ] S7-T1 (2 h) Accept ADR-0005, and create the household key and the recovery code, with a check that detects typing errors.
- [ ] S7-T2 (2 h) Encrypt and open changes, and bind each record to its household, device, and key.
- [ ] S7-T3 (2.5 h) Build pairing with a typed code first, then add the camera scan.
- [ ] S7-T4 (2 h) Build the revocation of a device and the recovery of a clean phone.
- [ ] S7-T5 (1.5 h) Write the threat model and the database inspection test, and delete all test entries before real use starts.

### S8 Reminders for both caregivers

Size M, 7 hours. Needs: S6, S7.

As a caregiver, I want a reminder when the feed window opens and closes, so that I can sleep without watching the clock.

**Acceptance criteria**

- AC1: both phones receive a push at the start and at the end of the window, 2 and 3 hours after the last feed by default.
- AC2: a feed that reaches the server from either phone moves the reminders on both.
- AC3: for reminders, the server stores only the times, the push subscriptions, and the pause setting of each device. The push text names no entry.
- AC4: a server restart loses no pending reminder, and the server drops a reminder that is more than 10 minutes late.
- AC5: each caregiver can pause reminders without an effect on the other.
- AC6: the application renews an expired push subscription when it opens.
- AC7: a server outage triggers an email within 10 minutes.

**Tasks**

- [ ] S8-T1 (1.5 h) Calculate the reminder times on the phone, and send only those times.
- [ ] S8-T2 (2.5 h) Build the stored schedule on the server, send each push to every active device, and remove expired subscriptions.
- [ ] S8-T3 (1 h) Build the permission and pause screen, and state that an unsent feed cannot move a reminder.
- [ ] S8-T4 (1 h) Set up the outage check.
- [ ] S8-T5 (1 h) Write the instructions for daily use, record gate G2, and publish Release 1.

**Gate G2:** a randomized test runs 10,000 changes on two devices with network loss, and both devices agree. Both caregivers then log for 7 days in both tools without a lost entry.

## E4 Reports

The application reproduces every total of the spreadsheet, creates a report for the pediatrician, and then replaces the spreadsheet. This epic completes Release 2.

### S9 Spreadsheet import

Size M, 10 hours. Needs: S7, S19.

As a caregiver, I want our history from the first days in the application, so that trends start at birth.

The import runs inside the application, because only a paired device holds the key.

**Acceptance criteria**

- AC1: the import reads the CSV exports of Feeds, Pumping, Diapers, and Growth, and skips the example rows.
- AC2: a feed across midnight belongs to its start date, and an untimed diaper stays untimed.
- AC3: a trial run lists each rejected row with its reason and changes nothing.
- AC4: a second import adds no entry, and a corrected row updates its entry.
- AC5: the import accepts only rows before a chosen cut-off time, so that entries logged in both tools never appear twice.
- AC6: no real export file can enter a commit.

**Tasks**

- [ ] S9-T1 (2 h) Read the four CSV layouts, including 12-hour times and empty cells.
- [ ] S9-T2 (2.5 h) Convert rows to entries, with midnight, untimed, and estimated cases, and match the logged-by names to the caregivers.
- [ ] S9-T3 (2 h) Derive a stable ID from the kind, the date, the start, and the position among equal starts, and apply the cut-off time.
- [ ] S9-T4 (2.5 h) Build the import screen with the trial run and the report of rejected rows.
- [ ] S9-T5 (1 h) Import the real export on a paired device, with the first day of G2 as the cut-off, and compare the entry counts.

### S10 Totals and trends

Size M, 10 hours. Needs: S19.

As a caregiver, I want today beside a normal day, so that I notice a change early.

**Acceptance criteria**

- AC1: the generated data set matches the spreadsheet in every daily column and average.
- AC2: one screen compares the last 24 hours, today, yesterday, and the average day.
- AC3: averages use full days only, and an incomplete day carries a label.
- AC4: the charts show feeds, breast minutes, bottle intake, pumping, longest gap, and weight.
- AC5: the public demo has its own address and storage, works without a server, and shows generated data only.

**Tasks**

- [ ] S10-T1 (2 h) Implement daily totals, full-day detection, and averages.
- [ ] S10-T2 (1.5 h) Compare all columns with the expected totals of the generated data set.
- [ ] S10-T3 (2 h) Build the comparison screen.
- [ ] S10-T4 (3 h) Build the six charts as accessible SVG with text alternatives.
- [ ] S10-T5 (1.5 h) Build and publish the demo mode.

### S11 Pediatric report

Size M, 10 hours. Needs: S10.

As a parent at a checkup, I want one page with the important numbers, so that the pediatrician has facts and not guesses.

**Acceptance criteria**

- AC1: the caregiver selects a period and receives one printable page on a computer, and one page to share or print on an iPhone.
- AC2: the page shows averages, daily totals, and growth since birth.
- AC3: estimated and untimed entries carry a mark with an explanation.
- AC4: a CSV export opens in Google Sheets with the column layout of the spreadsheet.
- AC5: every line equals the spreadsheet Report tab for the same period.

**Tasks**

- [ ] S11-T1 (1.5 h) Calculate the report values for any period.
- [ ] S11-T2 (3 h) Test printing in the installed PWA first, then design the one-page A4 layout. If the PWA cannot print, share a generated PDF file instead.
- [ ] S11-T3 (1 h) Mark estimated and untimed entries.
- [ ] S11-T4 (1.5 h) Write the CSV export.
- [ ] S11-T5 (1.5 h) Test sharing and printing from an iPhone and a computer.
- [ ] S11-T6 (1.5 h) Compare the report with the spreadsheet line by line.

### S12 Backup and restore drill

Size S, 5 hours. Needs: S8.

As a parent, I want a tested way back after a loss, so that a broken phone or server costs us nothing.

**Acceptance criteria**

- AC1: a device exports one encrypted backup file and restores it.
- AC2: a person who follows only the written guide restores a clean phone.
- AC3: a person who follows only the written guide replaces the server, and both phones register, synchronize, and receive reminders again.

**Tasks**

- [ ] S12-T1 (2.5 h) Build the encrypted export and the restore.
- [ ] S12-T2 (2.5 h) Write the guide, including the safe storage of the push keys, and perform the drill on a clean phone and a new server.

### S20 Key change after a lost phone

Size S, 5 hours. Needs: S7, S12.

As a parent, I want a new key after a phone disappears, so that its old key opens nothing that we log later.

**Acceptance criteria**

- AC1: after a revocation, new changes use a new key that the revoked device never receives.
- AC2: the other devices receive the new key without a repeated pairing and still read all old entries.
- AC3: the application shows a new recovery code and requires a confirmation that it is stored.
- AC4: an interruption at any step leaves every remaining device able to read all entries.

**Tasks**

- [ ] S20-T1 (2.5 h) Create the new key, and send it to each remaining device in a form that only that device can open.
- [ ] S20-T2 (1.5 h) Replace the recovery code, and keep the old key for old entries.
- [ ] S20-T3 (1 h) Test an interruption at each step and a revoked device that returns.

### S13 Parallel run and cutover

Size M, 10 hours over at least 14 days. Needs: S8, S9, S11, S12, S20.

As a caregiver, I want proof that the application matches the spreadsheet, so that I can give up the spreadsheet with confidence.

**Acceptance criteria**

- AC1: a daily comparison lists each difference between the two tools.
- AC2: each difference has a written cause.
- AC3: 14 consecutive days show zero lost entries and zero unexplained differences.
- AC4: the spreadsheet is read-only, and the application holds every spreadsheet entry exactly once.

**Tasks**

- [ ] S13-T1 (3 h) Write the command that compares a CSV export of the spreadsheet with a CSV export of the application.
- [ ] S13-T2 (3 h) Log every entry in both tools for 14 days, and record each difference in about 10 minutes a day.
- [ ] S13-T3 (2.5 h) Correct the causes, and restart the 14 days after a lost entry.
- [ ] S13-T4 (1 h) Compare all entries of both tools, and make the spreadsheet read-only. Do not import again, because both tools already hold the entries of these days.
- [ ] S13-T5 (0.5 h) Record gate G3, and publish Release 2.

**Gate G3:** 14 consecutive days show zero lost entries and zero unexplained differences.

## E5 Native applications

Tauri wraps the same Rust interface for Windows and macOS, and one test on an iPhone informs the decision about a native iOS application. This epic completes Release 3.

### S14 Desktop storage and pairing

Size M, 9 hours. Needs: S7.

As a caregiver at a desk, I want the application on my computer, so that I can log and review without my phone.

**Acceptance criteria**

- AC1: the SQLite adapter passes the storage test suite from S4 without a change to the suite.
- AC2: the installed desktop application reaches the server at its public address, pairs as a third device, and works offline.
- AC3: the credential store of the operating system holds the household key.
- AC4: the interface can call only the native commands that it needs.

**Tasks**

- [ ] S14-T1 (1 h) Connect the interface to the native storage commands, and limit the permissions of the shell from S1.
- [ ] S14-T2 (3.5 h) Write the SQLite adapter, and run the shared test suite.
- [ ] S14-T3 (1.5 h) Store the key in Windows Credential Manager and the macOS Keychain.
- [ ] S14-T4 (2 h) Connect to the public address through native requests, because an installed application has no local `/api` forward, and pair the computer as a third device.
- [ ] S14-T5 (1 h) Test offline use, restart, and return to the network.

### S15 Windows and macOS builds

Size M, 9 hours. Needs: S10, S14.

As a visitor to the repository, I want an installer for my system, so that I can try the application without a Rust setup.

**Acceptance criteria**

- AC1: a version tag creates both installers and their checksums in CI.
- AC2: each installer works on a computer without Rust or developer tools, and opens the demo without a server.
- AC3: the release page explains the first-start warning for unsigned applications.
- AC4: the application shows its version and commit, and reports a newer release.

**Tasks**

- [ ] S15-T1 (2 h) Extend the CI builds from S1 to a release workflow with installers for both systems. Give the macOS build an ad-hoc signature, because Apple silicon refuses unsigned code.
- [ ] S15-T2 (1 h) Add the icons, the version, and the About screen.
- [ ] S15-T3 (2 h) Test both installers on clean computers.
- [ ] S15-T4 (1.5 h) Write the installation guide and publish the checksums.
- [ ] S15-T5 (2.5 h) Add the notice for a newer release.

### S16 Desktop features

Size S, 5 hours. Needs: S8, S14.

As a caregiver at a desk, I want the time since the last feed in view, so that I do not open the application to check it.

**Acceptance criteria**

- AC1: the tray or menu bar shows the time since the last feed and updates every minute.
- AC2: each reminder appears once on the computer, as a native notification.
- AC3: a caregiver can turn on automatic start, which is off by default.

**Tasks**

- [ ] S16-T1 (2 h) Build the tray and menu bar icon.
- [ ] S16-T2 (2 h) Schedule native notifications from the synchronized feed window.
- [ ] S16-T3 (1 h) Add the setting for automatic start.

### S17 iOS decision

Size S, 4 hours. Needs: S14, S15, S16, and a Mac with Xcode.

As the developer, I want evidence from a real device, so that the yearly Apple fee is a decision and not a guess.

**Acceptance criteria**

- AC1: a Tauri build runs on one iPhone through a free Apple account.
- AC2: a record compares storage, start time, keyboard, and local notifications with the PWA. A free account cannot test push.
- AC3: ADR-0009 states the decision and the condition that would change it.

**Tasks**

- [ ] S17-T1 (1.5 h) Sign the iOS target from S1 with a free Apple account, and install it on one iPhone.
- [ ] S17-T2 (1.5 h) Compare storage, start time, keyboard, and local notifications with the PWA.
- [ ] S17-T3 (0.5 h) Write ADR-0009.
- [ ] S17-T4 (0.5 h) Record gate G4, and publish Release 3.

**Gate G4:** the desktop application passes every PWA test and stays in agreement with both phones for 7 days.

## Stretch goals

These goals have no size and no tasks yet. Each one becomes a story only after Release 2.

| Goal | Value | Needs |
| --- | --- | --- |
| Quiet hours and night shifts | Only the caregiver on duty wakes up | S8 |
| Reminders for pumping | A regular pumping rhythm | S8 |
| German report | Direct use at a German practice | S11 |
| Guest access | A grandparent or a midwife sees selected data | S7 |
| Sleep, medication, and temperature | One tool for all daily care | S5 |
| Signed iOS application with a widget | The last feed on the Lock Screen | S17 |
| Tested Android support | Use on any phone | S8 |
| A second child | One application for the whole family | S10 |
