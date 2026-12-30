# Verified Member 4 quality evidence

## Desktop prototype update

Rechecked with Python 3.13.1, the project's pinned Django dependencies, Node.js 22.12.0, and headless Edge against a local Vite production preview and a fresh synthetic SQLite database.

| Check | Observed result |
|---|---|
| Django check, migration check and API suite | Passed, 31/31 API tests |
| Vue typecheck and production build | Passed |
| Node queue and CSV tests | 9/9 passed with Node 22's type stripping flag |
| Original browser milestones | All 9 below reproduced |
| Learner display and keyboard | Saved 22 px and 28 px sizes applied; high contrast applied in child mode; skip link, avatar and activity focus verified |
| Counting practice | An offline two-out-of-three result produced 67% in the learner's progress and teacher report after reconnection |
| Responsive layout | No page-wide horizontal overflow in the practice and report at 320, 768 and 1920 px viewport widths; tested primary control targets were at least 48 px tall |
| Local production cache | Edge loaded a warmed stylesheet offline via the service worker. Cache Storage entries contained only built asset URLs |
| PDF | Generated and visually reviewed a one-page A4 report with synthetic records, summary and category counts |

The browser checks used emulated screen sizes and an isolated local preview. Physical tablets and smartboards, target learners, assistive technology, the final hosting environment and four-member integration still require acceptance testing. The Member 1 activity catalogue and rewards and Member 2's learner home remain unconnected.

## Original snapshot

Tested on the combined Member 3 + Member 4 snapshot, using the supplied development versions: Python 3.12, Django 6.1.4, DRF 3.18.3, PyJWT 2.15.1, SQLite, Node 24 and pnpm 11. A fresh temporary demo database was used for API and browser tests. No real learner results are contained in the delivered source.

| Check | Observed result |
|---|---|
| Django system check | Pass, no issues |
| Migration consistency | Pass, no model changes detected |
| Django API suite | 31 passed / 31 (18 original Member 3 + 13 new Member 4) |
| Vue / TypeScript typecheck | Pass |
| Vite production build | Pass |
| Node offline queue / CSV unit tests | 9 passed / 9 |
| Live Chromium browser flow | 9 milestones passed (below) |

## Browser evidence
The browser actually disconnected its network through Playwright, saved to IndexedDB, then reconnected. Only synthetic Member 3 fixture learners and Member 4 sample attempts were used.
- PASS: teacher dashboard without active classroom session
- PASS: actual IndexedDB save with browser offline
- PASS: automatic synchronization after reconnect
- PASS: child progress shows persisted sample
- PASS: teacher report shows synchronized progress, reward boundary explicit
- PASS: preference update via Member 3 API
- PASS: CSV download includes persisted record
- PASS: queued result not visible or sent for another learner
- PASS: same learner reauthorization resumes durable queued result

## Quality attribute trace
- Reliability: durable-first local storage, automatic retry, acknowledgement validation, backend unique completion ID and immutable replay. API tests exercise lost-ack replay and changed payload conflict; browser test demonstrates a network interruption.
- Security preservation: Member 3 authentication/role tests pass; new tests reject child access to teacher reports, teacher access to unassigned learners, child writes for another learner, closed-session write. Live browser test proves queued record survives invalidated classroom session and syncs only after the correct learner is authorized again.
- Maintainability: Member 4 keeps controller validation, service decisions and repository queries separate. Existing auth service and preference data are reused.
- Reward hook tests use mocks to verify adapter calling convention and rollback/retry; they do not validate the unseen Member 1 reward implementation.
- At the time of the original snapshot, production caching and the printed PDF were not exercised. See the desktop update above for local evidence.

Reproduce with commands in member4-readme.md and automated tests under backend/tests, frontend/tests, and scripts.
