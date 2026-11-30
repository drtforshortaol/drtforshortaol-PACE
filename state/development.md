# PACE development state

Updated November 29, 2026. Target branch `main`. Work proceeds on `dev/pace-v0.1-foundation-20261109` in [draft PR #1](https://github.com/drtforshortaol/drtforshortaol-PACE/pull/1). PASS is on for the approved development scope. Owner release authorization is pending.

## Current checkpoint

**M8 · Autonomous execution.** The approved two-run GitHub-triggered pilot
completed. The Controller verified and accepted both isolated results. The
first acceptance assigned the dependent task. The Controller issued its
contract and opened the second trigger draft. The pilot trigger is paused.
Hosted validation and a fresh-checkout queue recovery exercise both passed.
See [the recovery evidence](#hosted-validation-and-queue-recovery).

**M9 · Pilot release verification.** All five GitHub checks passed on the
Dining draft, including Share Basket in Chromium. The iPhone camera and native
share sheet are the next checks. See [the Dining evidence](#m9-dining-release-verification).

**Reconciled operational progress · about 65%.** Seven of the ten milestone
checkpoints have landed at their documented scope. M6 and M8 are partial,
and M9 release gates remain open. The estimate remains near 65% because PACE-EE adds core
verification and resumption work alongside the M8 improvements. Section weights
are still undefined. Group C is a post-operational backlog.

| Milestone | Acceptance gate | Status |
| --- | --- | --- |
| M0 — Foundation | Deterministic assignments, persisted state, initial AGE and RDE checks, and a validation workflow. | Prototype implemented. |
| M1 — Reconciliation | Version the master specification, decisions, and learning records using the available original and later evidence. | Committed on the development branch. See the reconciliation in [specification](../docs/specification.md), [amendments](../docs/amendments.md), and [lessons](../docs/lessons.md). |
| M2 — Validation | Explain failed validation and obtain GitHub validation of the full suite on a current development revision. | Complete. Full suite and controller validation passed on a fresh hosted run. |
| M3 — Controller | Demonstrate assignment through evidence-backed completion, preserve state through retry or interruption, and show recoverable progress. | Complete. Isolated lifecycle, recovery, progress, and concurrent updates verified locally and on GitHub. |
| M4 — PASS | Enforce on/off, approved progression, interruption, and authorization boundaries. | Complete for deterministic assignment. Hosted pause, resume, and authorization tests passed. |
| M5 — RDE and AGE | Validate research exchange and evidence tracking, ownership, and dependency boundaries. | Complete for the current controller. Hierarchical ownership, scoped worker grants, and durable RDE review and correction history passed hosted validation. |
| M6 — Building Blocks | Verify registry authority and implement discovery, registration, compatibility, and dependency tracking. | In progress. The [provisional PACE registry](../building-blocks/registry.json) supports discovery, registration, exact compatibility targets, and dependency checks. Registry authority and approval remain open. |
| M7 — Worker coordination | Execute independent worker contracts on isolated branches and validate integration. | Complete for operator-launched workers. Both pilot results passed scope and integration checks, with durable acceptance records. |
| M8 — Autonomous execution | Verify approved event-driven or scheduled execution, cost controls, and persistent progress between sessions. | Verified for the bounded two-run pilot. Two GitHub events launched isolated Work assignments. The recorded acceptance of the first assigned the second. Ongoing dispatch and controller orchestration outside the pilot remain open. |
| M9 — Pilot and release | Validate pilot behavior and recovery, verify the authorized review deployment, obtain release approval, and archive it. | In progress. Dining's corrected release checks and Share Basket browser verification passed in draft review. Share Basket iPhone acceptance and release approval remain open. Voice Perio Charting is a candidate for reusable simulated QA. |

## PACE-EE v1.0 roadmap

Group A operating protocols are adopted in the [specification](../docs/specification.md).
The [reconciliation](../docs/amendments.md#pace-ee-v10-reconciliation) records baseline
capabilities and command compatibility. Reuse the existing GitHub records and
test workflows for Group B.

| Capability | Milestone and verification |
| --- | --- |
| B1 Reusable tests | M8 preserves Python, simulated input, and hosted regression checks. M9 adds release and deployment verification. Evaluate Vitest or Playwright when the candidate app's existing stack and risk justify them. |
| B2 Project state | M8 verifies task dependencies, acceptance-to-assignment progression, and replay in isolated queue tests. M9 verifies release checkpoints and archive recovery. |
| B3 Context retrieval | M8 applies targeted resumption from the current checkpoint, relevant task and accepted decisions. Evaluate a task-specific retrieval view only if repeated reconstruction remains measurable. |
| B4 PASS commands | M8 preserves existing continue, pause, and status behavior, and evaluates new intents against executor limits. M9 evaluates the release intent against authorized release gates. |
| B5 Codex evaluation | M8 uses the observed Codex development and Work executions to evaluate capability, permissions, and resource requirements. Keep Python, Git, and hosted verification available independently. |
| B6 Efficiency indicators | Start with observable owner interventions, repeated research and defects, regressions and rework, milestone and handoff outcomes, measured test coverage, and corrected completion claims. Record only evidence available in current GitHub records. |

### Voice Perio Charting candidate

Identify the authorized app revision and approved behavior before selecting
a test harness. Start with synthetic input for continuous dictation,
automatic sextant advancement, period and dot interpretation, contextual number
recognition, and simulated microphone interruption alerts. Exercise unavailable
teeth, undo and correction, clear sextant, clear chart, and approved behavior
that should survive changes. Record browser, actual microphone, clinical, and
Eaglesoft evidence as distinct checks. Use essential owner testing after
simulated checks have isolated the remaining question.

### Post-operational backlog

- PACE Control Center and centralized application portfolio management.
- Advanced automated resource allocation and automatic model selection where supported.
- Cross-project knowledge sharing and advanced efficiency analytics.
- External AI infrastructure and services.

Revisit a deferred capability when it is essential to operational completion
or its expected benefit justifies implementation and maintenance costs.

## Validation evidence and resumption

- Baseline `2ca52349a529a6085ffd3c3204aa7e70a8e1cec9` passed 15 unit tests and controller validation locally with Python 3.12.
- GitHub Actions [run 42671818214](https://github.com/drtforshortaol/drtforshortaol-PACE/actions/runs/42671818214), November 9, reported an internal server error before a job was created. The job listing returned zero jobs, so no job log exists for this attempt. GitHub previously reported success in [run 42671759711](https://github.com/drtforshortaol/drtforshortaol-PACE/actions/runs/42671759711) at `350eac3`, an earlier revision.
- The unchanged workflow passed both validation steps in [run 46294884944](https://github.com/drtforshortaol/drtforshortaol-PACE/actions/runs/46294884944) on reconciliation commit `01ebd790037a1bb7900c9565b6e846aa56d452de`, closing M2.
- Controller tests on Linux verified an isolated assignment-to-outcome lifecycle, recovery after interrupted snapshot replacement or report failure, and preservation of concurrent updates. All 19 tests passed on controller revision `147c7d6e3178680ce6285b83f8e04cd4c9bcdd4e` in [run 46295026041](https://github.com/drtforshortaol/drtforshortaol-PACE/actions/runs/46295026041). Windows lock behavior awaits platform validation.
- PASS persists its paused state across CLI invocations, skips assignments with recorded blockers, and enforces the development-only ownership boundary. All 23 tests passed on PASS revision `2fe9dac2a42d11d0abd8993e21b5a7ce091ced73` in [run 46295245525](https://github.com/drtforshortaol/drtforshortaol-PACE/actions/runs/46295245525).
- M5 now validates declared dependencies and accepts an optional read-only batch of RDE records. The [baseline GitHub run](https://github.com/drtforshortaol/drtforshortaol-PACE/actions/runs/46295444177) passed 25 tests. The M5 integration now enforces hierarchical authorities and explicit worker-to-module grants in the normal controller workflow. The RDE review CLI appends evidence-bearing events, retains original sources, and safely handles retries. All 41 tests passed on revision `3c7f4869dc77091a3f2df41917ce546b613a8a6b` in [GitHub run 46296213096](https://github.com/drtforshortaol/drtforshortaol-PACE/actions/runs/46296213096). Review evidence was synthetic. Independent workers developed the two changes in isolated local worktrees and the controller integrated them in the development branch.
- The Building Blocks CLI returns compatible candidates and checks exact dependency versions and approval declarations. The two initial candidates link to the M5 source revision and hosted validation. The [M6 GitHub run](https://github.com/drtforshortaol/drtforshortaol-PACE/actions/runs/46296451585) passed all 45 tests. Registry entries remain provisional while authority is investigated.
- [Task state](tasks.json) is authoritative for assignments and [reports](reports.json) contains the prototype cycle snapshot. The pilot items are `EATERY-R01` (sourced restaurant audit) and `EATERY-T01` (non-destructive basket test plan). Both deliverables are accepted in the task snapshot. The MBA Nearby Dining `main` ref was `b74082f654dd866bedfafe1c6301b150f25515b2` and the historical `qc/integrated-test-20261108` ref was `0774b38836cb55497dc77601efd3e3a8481da925` at inspection. Both refs were rechecked before the pilot work and still pointed to the recorded revisions.

## M7 worker evidence

Each worker performed the stated task independently in a separate Git
worktree based on PACE revision `b62763fbded1fc178b6db17a347f30c3b68bc4e1`.
PACE verified the local worker histories and matched their trees when
publishing the corresponding GitHub branches.

| Task | Scope | Deliverable and revision |
| --- | --- | --- |
| EATERY-R01 | `research/eatery-audit/` | [One-record audit](../research/eatery-audit/EATERY-R01.md) · [Worker branch commit](https://github.com/drtforshortaol/drtforshortaol-PACE/commit/51205b85f2b5054d2c945342914bc979f47b6bac) |
| EATERY-T01 | `app/eatery-tests/` | [Share Basket test plan](../app/eatery-tests/share-basket-test-plan.md) · [Worker branch commit](https://github.com/drtforshortaol/drtforshortaol-PACE/commit/4a7727839826ed47b290ad459c26456f0d7b089e) |

A fresh checkout confirmed that [integration commit `e61ed36`](https://github.com/drtforshortaol/drtforshortaol-PACE/commit/e61ed3656e54134e760c01e0ddfba9cffbd7a303)
contains both worker commits as parents and preserves their scoped output.
Both contract results were accepted against that commit. [Hosted integration validation](https://github.com/drtforshortaol/drtforshortaol-PACE/actions/runs/46297791419)
passed. This was a live, operator-launched demonstration.

The controller reproduced the pinned Dining baseline's guest/offline test
failure at its record-count assertion. It expects 208 records and the data
contains 209. The plan preserves that finding and lists the separate browser
and device checks still to run. The restaurant audit records conflicting and
unknown evidence for separate review. These assignments produced development
artifacts for PACE. Production Dining content and behavior were read in place.

## Building Blocks provenance

The Nov 15 discussions describe a local empty starter and propose publishing it at
`MBA-hub-v2/building-blocks/registry.json`. The path was absent from the inspected
PACE, MBA Nearby Dining, and MBA Hub V2 histories. Searches of the accessible
owner repositories and historical files yielded no published catalog or approved
entries to import. The PACE development registry holds only candidates backed by
the current repository's source and validation history. Verify an authoritative
catalog or approval decision before promoting records.

## M8 feasibility evidence

- GitHub scheduled workflows run from the default branch and may be delayed. A PACE schedule on the existing repository would require default-branch approval. MBA Nearby Dining provides a precedent for a scheduled deterministic audit with verified hosted runs. [GitHub schedule documentation](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule) · [Dining example run](https://github.com/drtforshortaol/MBA-nearby-dining/actions/runs/46293470163)
- The Codex GitHub Action documents API-key authentication. OpenAI restricts the documented ChatGPT-managed runner credential procedure to non-public repositories. PACE's public repository uses scoped Work access for the one-time pilot below. Codex Cloud can run a started task while the user's computer is asleep. An unattended PACE queue still needs a verified trigger, worker limits, and durable completion records. [Codex GitHub Action](https://learn.chatgpt.com/docs/github-action) · [Non-interactive authentication](https://learn.chatgpt.com/docs/non-interactive-mode#authenticate-in-automation) · [Codex Cloud](https://learn.chatgpt.com/docs/cloud)

- The development-branch push workflow uses a standard GitHub-hosted runner and
  read-only repository permissions. It executes a deterministic planning and
  receipt-verification pass from the checked-in snapshot, then uploads its
  results as an Actions artifact. PASS mode is checked in the same snapshot.
  Commit history remains authoritative for task state, and the run performs no
  automatic promotion of proposals. Runs have a five-minute timeout, serialize
  by branch, and retain the receipt artifact for 30 days.
  [GitHub push events](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#push) ·
  [GitHub Actions billing](https://docs.github.com/en/actions/concepts/billing-and-usage)
- ChatGPT Work supports scoped GitHub pull-request triggers for eligible Plus
  accounts. This is a possible existing-subscription trigger. Pull-request-based dispatch still needs its own execution proof and
  usage limits. The pilot below used a one-time Work task.
  [Event-triggered Work tasks](https://help.openai.com/en/articles/10291617-scheduled-tasks-in-chatgpt)

### Verified development-branch execution

[Run 46298580033](https://github.com/drtforshortaol/drtforshortaol-PACE/actions/runs/46298580033)
was triggered by a push to the development branch at commit
`bc4c1c69e43596fbd5dcd2285d1b3f750099c70c`. The job recorded PASS ON, zero
new assignments, and two reverified worker results. It uploaded the
`pace-controller-receipt` artifact and completed the tracked state comparison.
A fresh detached checkout reproduced the exact JSON SHA-256
`6d8a43898be58186b16610f3f02aad7a3fdb68e0a79a01369c3f393b0939ea07`.
[Validation run 46298585360](https://github.com/drtforshortaol/drtforshortaol-PACE/actions/runs/46298585360)
passed all 54 tests.

### Verified background worker pilot

On November 29, 2026, a one-time ChatGPT Work task independently executed
`PACE-M8-R01` under PASS ON. The controller inspected the completed Work
record and independently fetched the same Git commit it reported. The
commit time fell within the Work execution window. The worker used the
pinned base `eebc73d4450685fba9e6c17c14be90df923e38a9` and changed only
`research/m8-worker/runner-observation.md` on `workers/PACE-M8-R01`.
[Worker commit](https://github.com/drtforshortaol/drtforshortaol-PACE/commit/4b931684e3af4a7ea1fd7a89efcb8db251b69856)

The controller verified the Git history against the contract and separately
checked both GitHub job logs and artifact records. The observation matches
the evidence. The two earlier hosted controller runs each reverified two
accepted worker receipts and uploaded a receipt artifact.
[Worker observation](../research/m8-worker/runner-observation.md)

The result was integrated in `63e08c888530f7d0318d428608fb1470faad6b7c`
as a descendant of the worker commit. PACE recorded both required checks in
the accepted task, and the local controller reverified all three accepted
results from their pinned Git commits. All 54 local tests passed.
[Integration commit](https://github.com/drtforshortaol/drtforshortaol-PACE/commit/63e08c888530f7d0318d428608fb1470faad6b7c) ·
[Accepted tasks](tasks.json)

The [two-run pilot](#verified-two-run-dispatch-pilot) extended this result to
two GitHub-triggered assignments with a persisted dependency between them.

### Dependency-aware assignment

The previous controller assigned a synthetic dependent even when its declared
prerequisite had failed. It checked readiness, worker scope and interruption
state without reading the task dependency graph. The corrected controller
validates the graph, waits for every prerequisite to complete with evidence,
and leaves independent work eligible. Task records without dependencies still
work. Local regression checks exercise failure, invalid graphs, acceptance
evidence, the GitHub runner's planning path, and worker contract issuance.
The Controller reverified all three existing worker receipts from pinned
Git commits against the updated code.

All 60 tests and controller validation passed locally. An isolated synthetic
CLI exercise used a scoped Git integration and recorded acceptance before the
runner proposed the dependent task. Replaying acceptance preserved the task
snapshot, repeated planning produced the same receipt, and the dependent
assignment persisted after PASS resumed. The tracked queue holds three
completed tasks at this checkpoint. The hosted controller produced a planning
receipt.

### Advancement after reviewed acceptance

`pace.workers accept --advance` checks the existing worker contract, integration,
and review evidence, then applies the existing scheduler under the task lock.
Acceptance and assignment use one atomic task snapshot. PASS OFF records the
acceptance while pausing assignment. Replaying the same acceptance returns the
stored receipt and leaves the queue alone. The existing acceptance command keeps
its receipt format and behavior.

The local suite passed 61 tests. The new test uses an isolated Git integration
and synthetic evidence to verify approval requirements, PASS ON and OFF,
compatibility, and replay.

### Verified two-run dispatch pilot

The owner authorized two background runs on isolated development branches
using the existing ChatGPT subscription on November 29, 2026. A single Work
trigger matched two draft PR titles and the verified repository author. Each
draft opening started one distinct background run. The Controller retained
both task contracts, the scoped Git history, and the review references in the
[accepted queue](tasks.json). Times below are Pacific on November 29.

| Task | Trigger and queue | Work execution and worker commit | Accepted integration |
| --- | --- | --- | --- |
| PACE-M8-R02 | [Draft #5](https://github.com/drtforshortaol/drtforshortaol-PACE/pull/5) · [Queue `b54822c`](https://github.com/drtforshortaol/drtforshortaol-PACE/blob/b54822cc387f2048afd13df7122b6fda7e0c05d2/state/tasks.json) | `18:15:02–18:16:42` · [Commit `3f4c6db`](https://github.com/drtforshortaol/drtforshortaol-PACE/commit/3f4c6db3c95247e62419b356b896ec89b5d6ee2d) | [`b959a61`](https://github.com/drtforshortaol/drtforshortaol-PACE/commit/b959a612c1a65830a34c348cf0256ddc698afdfe) |
| PACE-M8-D01 | [Draft #6](https://github.com/drtforshortaol/drtforshortaol-PACE/pull/6) · [Queue `a97058d`](https://github.com/drtforshortaol/drtforshortaol-PACE/blob/a97058df5a842a6ffbfe43e6b508b1ea8b35aa79/state/tasks.json) | `18:18:28–18:20:27` · [Commit `98677ed`](https://github.com/drtforshortaol/drtforshortaol-PACE/commit/98677ed5a0cc7ee33bb2cc8eae51384c596daf64) | [`bdc48fd`](https://github.com/drtforshortaol/drtforshortaol-PACE/commit/bdc48fd412901addeb031d5fdae37bc33948e675) |

The Controller matched each Work result to its draft, pinned queue, worker
branch, one-file commit, and execution window. The research worker checked
the pinned hosted evidence. The development worker verified the prerequisite
and documented the regression checks. After independent review, the first
`accept --advance` recorded acceptance and assigned D01 in the same snapshot.
The Controller then issued its contract and opened draft #6. Replaying the
second acceptance returned its receipt and preserved the queue bytes. The
trigger was paused after the second run. An independent checkout reverified
five worker receipts.

The development worker found an intermediate CI failure. The architecture
test passed the empty `worker` field of a waiting task to the scope check. The
Controller correctly uses the preferred worker while a task is ready. The
test now uses the Controller's queue validator. The original failure was
reproduced on the pinned intermediate revision. The same revision with the
test correction and the final accepted queue both passed locally.
[Intermediate CI failure](https://github.com/drtforshortaol/drtforshortaol-PACE/actions/runs/46340028639)

### Hosted validation and queue recovery

At accepted queue revision `06c22527f1d7e5046a8837042300616a0623aa45`,
[GitHub validation](https://github.com/drtforshortaol/drtforshortaol-PACE/actions/runs/46340601332)
passed all 61 tests and controller validation. The
[hosted controller run](https://github.com/drtforshortaol/drtforshortaol-PACE/actions/runs/46340601310)
reverified five receipts, proposed zero new assignments, and uploaded
`pace-controller-receipt` (artifact `15341872273`). A fresh full-history GitHub
checkout reproduced the receipt SHA-256 recorded in the hosted job log,
`06d3c0b8bc6dd323ef91c0f6ac70222e241dfcf249971b927c4c3b57c339a9e9`.
The receipt identifies the accepted task snapshot by SHA-256
`d7837280d87b880aeb1a538ba51d615dae771678f3105876cea28d72f51e3c78`.

The recovery exercise used temporary copies of the two pinned queue snapshots,
the published worker refs, and the original review references. Separate CLI
invocations reconstructed these checkpoints from GitHub:

- Accepting R02 with `--advance` under PASS ON assigned D01. Issuing D01's
  recorded contract then reproduced the draft #6 queue byte for byte.
- Under PASS OFF, R02 acceptance persisted and D01 stayed ready. After
  `pass-on`, replaying the same acceptance returned its saved receipt and left
  the queue unchanged. A new `cycle` assigned D01. Issuing its contract again
  reproduced the draft #6 queue byte for byte.
- Accepting D01 at its integration revision reproduced the final published
  queue byte for byte. Replaying that acceptance preserved the queue.

At resumption, read the current committed queue and PASS mode first. For an
assigned task with a published worker result, fetch its contracted worker
branch and verify the tip against the reported full commit ID before accepting
the reviewed integration. If a prerequisite was accepted while PASS was off,
resume with `pass-on` and `cycle`. An acceptance replay only returns the saved
receipt. This recovery exercise replayed recorded events in temporary state.
The two original dispatches remain the live background evidence. A new live
dispatch requires a fresh scoped assignment and owner authorization.

## M9 Dining release verification

MBA Nearby Dining v3.0.27 was still at
[`b74082f`](https://github.com/drtforshortaol/MBA-nearby-dining/tree/b74082f654dd866bedfafe1c6301b150f25515b2)
on `main`. The [hosted release smoke run](https://github.com/drtforshortaol/MBA-nearby-dining/actions/runs/44682999550)
stopped before browser execution because the release verifier expected 208
eateries. The same check failed locally. The source data and release metadata
both contain 209, a count introduced with
[v3.0.23](https://github.com/drtforshortaol/MBA-nearby-dining/commit/9355b68).
The guest/offline test also expected an earlier photo-cache expression.

The [test-only patch](../app/eatery-tests/release-checks-v3.0.27.patch) uses
the release metadata count in all four affected checks. The guest/offline
test runs the service worker install handler under Node with a simulated cache
and checks the assets it requests, including primary and secondary photos.
In disposable copies, it caught both a record-count mismatch and a worker
that omitted secondary photos. Development applied the patch in a detached
checkout. Reapplying it to a clean checkout at the same revision reproduced
the patch byte for byte. Both copies passed these six checks on Node 24.22.3:

```sh
node tests/guest-offline-contract.mjs
node tests/hours-data-regression.mjs
node scripts/validate.mjs
node scripts/verify-release.cjs
node scripts/check-release-integrity.mjs
node tests/update-contract.mjs
```

For recovery, use a clean checkout of the pinned Dining revision and apply
the saved patch with `git apply --check --unidiff-zero PATCH` followed by
`git apply --unidiff-zero PATCH`, with `PATCH` pointing to the saved file.

The [published Dining site](https://drtforshortaol.github.io/MBA-nearby-dining/)
returned byte-identical copies of `index.html`, `app.js`, `sw.js`,
`qr-local.js`, and the two data files `metadata.json` and `eateries.json`
from the pinned revision. This verifies those deployed files.

### Hosted Dining review

On November 29, 2026, the owner approved applying the patch to a Dining review
branch and running the hosted browser checks. The Controller opened
[draft PR #172](https://github.com/drtforshortaol/MBA-nearby-dining/pull/172)
at review head `b76dfd3c70b18098e92267945a7b16eaf0f8b145` with the four test
and validation files in the patch. GitHub Actions checked out synthetic merge
revision `82227bf7d5c8f1fd84c67707eea6f1059a443f5f` against the pinned base.

- [Release smoke](https://github.com/drtforshortaol/MBA-nearby-dining/actions/runs/46347784802)
  passed JavaScript syntax and the 209-record release check, then executed
  Chromium 141 at a mobile viewport. The browser passed search, pagination,
  map zoom and reset, and offline list and map reload.
- [Guest/offline contract](https://github.com/drtforshortaol/MBA-nearby-dining/actions/runs/46347784783),
  [hours data regression](https://github.com/drtforshortaol/MBA-nearby-dining/actions/runs/46347784806),
  [app validation](https://github.com/drtforshortaol/MBA-nearby-dining/actions/runs/46347784795),
  and [release integrity](https://github.com/drtforshortaol/MBA-nearby-dining/actions/runs/46347784816)
  passed on the draft.

### Hosted Share Basket verification

The [Share Basket smoke test](https://github.com/drtforshortaol/MBA-nearby-dining/blob/41975c6b61d32981aeedaba8704e54a6a063841d/scripts/share-basket-smoke.cjs)
extends the existing hosted browser run in the approved Dining review branch.
All five checks passed at review head `41975c6b61d32981aeedaba8704e54a6a063841d`.
The [browser job](https://github.com/drtforshortaol/MBA-nearby-dining/actions/runs/46353496042)
used merge revision `b8157cbe59bd3ab214b46ce7a2b7adbc5afe85a2` and separate
Chromium guide and guest profiles on a loopback test origin. It verified the
ten-item limit, selection order, clipboard link, guest navigation, invalid link,
offline reload and QR rendering, removal, and reset. The guest opened both the
original and reduced share links and displayed the corresponding selections.

Owner action is required for the two [iPhone checks](../app/eatery-tests/share-basket-test-plan.md#iphone-acceptance):
scan the app's QR in Camera and open and dismiss the native share sheet in Safari.
Dining release approval is a separate decision.
