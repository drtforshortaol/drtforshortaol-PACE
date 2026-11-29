# PACE lessons register

Add a record at a milestone review, after a recurring failure, or when a workaround becomes reusable. Use the next stable ID and link the evidence. Describe unknown causes as open, and record the scope of the evidence. The controller reviews candidates during reconciliation. If an observation becomes a PACE rule, link the amendment and track implementation by milestone.

```markdown
## PACE-Lnnn · Short description

- Project and date
- Problem and root cause
- Successful solution and unsuccessful approaches
- Applicable architectural rules and reusable Building Blocks
- Recommended PACE improvement
- Approval and implementation status
- Evidence
```

## PACE-L001 · Verify workflow startup

- Project and date — PACE, reviewed November 29, 2026.
- Problem and root cause — GitHub Actions run 42671818214 failed before scheduling any job. The run annotation reports an internal GitHub server error. The underlying GitHub service cause is unknown.
- Successful solution and unsuccessful approaches — The exact source revision passed all 15 unit tests and controller validation locally on Python 3.12. GitHub's job listing was empty. The unchanged workflow completed both verification steps in [fresh run 46294884944](https://github.com/drtforshortaol/drtforshortaol-PACE/actions/runs/46294884944).
- Applicable architecture and reuse — Tie validation evidence to its system and commit. Keep unit test output and hosted workflow results separately. No reusable component identified.
- Recommended PACE improvement — Check for a scheduled job and read workflow annotations before changing application code for a failed CI status with no job logs.
- Approval and implementation status — Evidence separation is adopted as a reporting rule. Startup diagnosis is recorded here for reuse.
- Evidence — [Failed run and annotation](https://github.com/drtforshortaol/drtforshortaol-PACE/actions/runs/42671818214).

## PACE-L002 · Verify the built integration boundaries

- Project and date — RCL and MBA Hub V2, November 14, 2026.
- Problem and root cause — Integration needed contextual navigation, offline behavior, and isolation of a development-only app from the tester build. Removing a registry entry alone leaves files in the bundle.
- Successful solution and unsuccessful approaches — Reuse the Hub navigation contract and assert the tester registry and staged files both exclude the app. The recorded checks cover the built package. Browser and device acceptance were separate gates in the integration record.
- Applicable architecture and reuse — Hub owns navigation and app registration. Client apps consume the Hub contract. The existing Hub interface is a reuse precedent.
- Recommended PACE improvement — Verify integrated outputs against the requirements of each audience and use actual device evidence for device-specific behavior.
- Approval and implementation status — Adopted as a general workflow rule in PACE. The Hub test implementation belongs to the Hub project.
- Evidence — [Integration findings](https://github.com/drtforshortaol/drtforshortaol-PACE/blob/020d4c1d7a88609369b0004962e2daf10b595c98/rcl/hub-v2-integration-findings.md) · [Controller cycle 008](https://github.com/drtforshortaol/drtforshortaol-PACE/blob/f5f82f2b25c45cc7ab2a2beeb0d6d2c33700070c/rcl/cycle-008.md).

## PACE-L003 · Preserve task state when reporting fails

- Project and date — PACE, November 29, 2026.
- Problem and root cause — The controller derived its cycle report from task state. An update could overwrite another process's work or leave a partial snapshot.
- Successful solution and unsuccessful approaches — Serialize writes across CLI processes and atomically replace the authoritative snapshot. Keep progress queries available from that snapshot when writing the derived report fails.
- Applicable architecture and reuse — The controller owns task state. Consumers can regenerate a report from the current authoritative data. The storage pattern is a reusable candidate.
- Recommended PACE improvement — Exercise interrupted writes and concurrent updates using isolated task data.
- Approval and implementation status — Implemented and verified in the controller prototype.
- Evidence — [Controller verification run](https://github.com/drtforshortaol/drtforshortaol-PACE/actions/runs/46295026041).

## PACE-L004 · Separate evidence from reuse approval

- Project and date — PACE Building Blocks, November 29, 2026.
- Problem and root cause — The charter referenced a registry path and earlier discussions proposed its location. The available records described an empty starter. The inspected repository history supplied no published catalog.
- Successful solution — Give the development registry provisional authority, link candidates to pinned source and test evidence, and verify compatibility across dependencies during discovery.
- Applicable architecture and reuse — Keep the registry authoritative for its own recorded decisions. Candidates reference their source repository and test run.
- Recommended PACE improvement — Record a verified registry location and reuse approvals in version control when available.
- Approval and implementation status — Candidate discovery and registration are implemented. Registry authority is open.
- Evidence — [PASS reuse requirements](specification.md#building-blocks) · [Registry](../building-blocks/registry.json).

## PACE-L005 · Verify the complete worker branch history

- Project and date — PACE and MBA Nearby Dining pilot, November 29, 2026.
- Problem and root cause — A net diff can hide an out-of-scope edit that a worker later reverted. Integration can also alter reviewed content.
- Successful solution — Pin the worker base, check each commit's changed paths, and confirm the integration contains the worker commit and unchanged scoped content. Keep check references in the accepted task record.
- Applicable architecture and reuse — AGE owns worker scope declarations. The controller owns acceptance and integration evidence.
- Recommended PACE improvement — Distinguish live operator-launched workers, background execution, and deployment when reporting progress.
- Approval and implementation status — Implemented and verified for both pilot contracts. Background execution remains open.
- Evidence — [Integrated pilot branches](https://github.com/drtforshortaol/drtforshortaol-PACE/commit/e61ed3656e54134e760c01e0ddfba9cffbd7a303).

## PACE-L006 · Reproduce a hosted controller result from Git

- Project and date — PACE, November 29, 2026.
- Problem and root cause — A hosted checkout can lack local worker branches. Branch tips can also advance after a result was accepted.
- Successful solution — Recheck the recorded worker and integration commits directly. Write the input commit and task digest into the run receipt and compare the receipt hash from a detached checkout.
- Applicable architecture and reuse — Git tracks accepted task state and work provenance. The hosted controller produces a reviewable plan and verification receipt.
- Approval and implementation status — Verified for development-branch events. Unattended AI worker launch remains an M8 gate.
- Evidence — [Hosted controller run](https://github.com/drtforshortaol/drtforshortaol-PACE/actions/runs/46298580033).

## PACE-L007 · Check unattended work against the Git contract

- Project and date — PACE, November 29, 2026.
- Problem and root cause — A background task can report completion before its result is checked against the approved branch, base commit, and writable scope.
- Successful solution — Match the completed Work record to a fetched Git commit, verify the worker's changes and independent sources, and record acceptance after integrating the exact result.
- Applicable architecture and reuse — Work executes the scoped assignment. Git preserves the worker result and PACE records its integration and required checks.
- Approval and implementation status — Verified for one unattended run. Recurring queue dispatch and automatic advancement remain open.
- Evidence — [Background worker pilot](../state/development.md#verified-background-worker-pilot).
