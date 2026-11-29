# PACE development state

Updated November 29, 2026. Target branch `main`. Work proceeds on `dev/pace-v0.1-foundation-20261109` in [draft PR #1](https://github.com/drtforshortaol/drtforshortaol-PACE/pull/1). PASS is on for the approved development scope. Owner release authorization is pending.

The expanded-scope estimate moved from **about 60% to about 65%** after the unattended worker pilot produced a scoped commit and the controller accepted it. Milestone acceptance gates below have no numerical weights yet.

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
| M8 — Autonomous execution | Verify approved event-driven or scheduled execution, cost controls, and persistent progress between sessions. | In progress. Development-branch pushes run the deterministic controller. A one-time unattended Work run produced a scoped commit that the controller verified, integrated, and accepted. Recurring dispatch and automatic advancement remain open. |
| M9 — Pilot and release | Validate both pilot assignments and recovery, obtain release approval, verify deployment, and archive it. | Pending. |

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

The one-time run is complete. Recurring dispatch from the queue and automatic
advancement after worker completion still require an end-to-end test.
