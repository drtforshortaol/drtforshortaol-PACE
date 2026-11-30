# PACE amendment history

Use stable IDs and add new entries when an adopted rule changes or an open proposal is resolved. Cite the decision and its evidence. Repository status and implementation evidence live in [development state](../state/development.md).

| ID | Date | Disposition | Decision and provenance |
| --- | --- | --- | --- |
| PACE-A001 | 2026-11-09 | Baseline | Original owner handoff establishes research and relationships before architecture, then prototype, build, test, and release. It specifies a GitHub controller, independent RDE and AGE, two workers where feasible, persistent state, the MBA Nearby Dining pilot, and explicit approvals for production, destructive work, major architecture changes, and paid services. The same-day v0.1 prototype archive and the development branch history document the small deterministic implementation and proposed GitHub task discovery and immutable event history. |
| PACE-A002 | 2026-11-14 | Project precedent | RCL split source extraction and prototype assembly, set first-review acceptance gates, and set owner review before feature expansion. Its Hub integration used the existing navigation contract and tested isolation at the built registry and file levels. [Controller plan](https://github.com/drtforshortaol/drtforshortaol-PACE/blob/f5f82f2b25c45cc7ab2a2beeb0d6d2c33700070c/rcl/controller-plan.md) · [Integration findings](https://github.com/drtforshortaol/drtforshortaol-PACE/blob/020d4c1d7a88609369b0004962e2daf10b595c98/rcl/hub-v2-integration-findings.md) · [Cycle 008](https://github.com/drtforshortaol/drtforshortaol-PACE/blob/f5f82f2b25c45cc7ab2a2beeb0d6d2c33700070c/rcl/cycle-008.md) |
| PACE-A003 | 2026-11-15 | Provisionally complete charter | PASS Charter v1.0 defines default-on authorized progression, ownership, source and asset hygiene, recoverable releases, independent workers, reuse checks, and evidence-based reporting. It also specifies charter maintenance through version control. Reconciled into the [PASS charter section](specification.md#pass-operating-charter). |
| PACE-A004 | 2026-11-20 / 29 | Adopted | The owner's Building Blocks discussion records library-first reuse and conversational brainstorming followed by PACE assembly. Preserve the existing MBA Building Blocks source name. The Nov 29 handoff names the universal PACE capability Building Blocks. A single catalog with categories and proposed promotion rules remain design candidates beyond the approved compatibility and validation requirements. |
| PACE-A005 | 2026-11-29 | Adopted as development rules | The owner handoff directs early feasibility, regression protection, automatic checkpoints, root-cause analysis, persistent learning, and evidence for each execution state. The [master specification](specification.md) consolidates those requirements and the project precedents. Automation for these rules is tracked by milestone. |
| PACE-A006 | 2026-11-29 | Open designs | Retain SEE as an optional capability. Investigate agent adapters, exact event and schedule design, GitHub task discovery, and evidence-backed learning automation during their milestones. The owner handoff calls for a working execution mechanism and keeps new paid services subject to approval. |
| PACE-A007 | 2026-11-09 | Recovered baseline | The original handoff specifies research readiness before substantial development and explicit worker contracts with scope, permitted files, branch or workspace, acceptance criteria, tests, and completion status. The preceding owner blueprint establishes the next usable release as the measure for each cycle and separates stored data from presentation. The owner also approved exploring existing coding agents before building custom coordination and preserving seamless resumption across sessions. |
| PACE-A008 | 2026-11-10 | Project precedent and open designs | Dining's [deterministic audit workflow](https://github.com/drtforshortaol/MBA-nearby-dining/blob/b74082f654dd866bedfafe1c6301b150f25515b2/.github/workflows/eatery-research-controller.yml) and its [manual AI proposal workflow](https://github.com/drtforshortaol/MBA-nearby-dining/blob/3d943c6039528708e2d26bdbb53f2b1c0c76c2a0/.github/workflows/eatery-ai-research.yml) are separate designs. A [scheduled audit succeeded](https://github.com/drtforshortaol/MBA-nearby-dining/actions/runs/46293470163) on Dining's main branch, and the observed cadence varied. The AI workflow remains manual on an experimental branch and requires separate authorization and credentials. The [RDE migration drafts](https://github.com/drtforshortaol/MBA-nearby-dining/blob/fcdc3fa3cf5b962bb3122e55748687bdc9b96148/docs/rde/architecture.md) propose preserving unknown legacy fields, pinning inputs, and verifying semantic round trips before migration. The [verification baseline](https://github.com/drtforshortaol/MBA-nearby-dining/blob/0183b5fae2a127c50f376394af754c7ea824e92b/docs/research-verification-baseline-2026-11-10.md) separates structural coverage from new factual verification. Hub V2 [AGE rule and test branches](https://github.com/drtforshortaol/MBA-hub-v2/commit/1654149021943ab7e92f45fe92bf4af60d9ba63d) give examples of artifact parity and adverse relocation checks for M5. |
| PACE-A009 | 2026-11-29 | Adopted operating protocols | The owner's PACE-EE v1.0 handoff adopts resource and context management, GitHub as the permanent development record, scaled QA gates, recoverable checkpoints, focused owner participation, and evidence-based session reports. It assigns implementation to existing milestones, nominates Voice Perio Charting for simulated QA, and defers discretionary enhancements. [Adopted specification](specification.md) · [Implementation roadmap](../state/development.md#pace-ee-v10-roadmap) |

The reconciliation used the Nov 9 owner handoff excerpts and prototype archive, the Nov 15 PASS Charter, the Nov 20 owner decision excerpts, pinned GitHub history, and the Nov 29 owner handoff. Earlier conversation retrieval provides excerpts. Additional records may support future amendments.

## PACE-EE v1.0 reconciliation

This comparison uses the verified PACE baseline `98cab873842027b3c32e6a8b03c0fee68e794bf1`.
Group A is adopted in the specification. Implementation status below refers to
the capability available at that baseline. The development state tracks changes
since reconciliation.

| Handoff area | Baseline status | Resolution |
| --- | --- | --- |
| A1 Resource management | Partial | Net Progress and Building Blocks already favor reuse. Add proportional analysis, batching, concise updates, and evidence for automated model selection. |
| A2 Context management | Partial | Reuse persistent Git-backed checkpoints. Resume from the current records and carry incremental handoffs. |
| A3 Permanent knowledge | Implemented | Reuse the specification, amendment history, development state, task queue, lessons, and GitHub Actions and Git history. |
| A4 QA and independent validation | Partial | Preserve existing integration and regression checks. Adopt the explicit behavior-to-review-deployment gates and return failed verification to Development. |
| A5 Approved functionality | Partial | Reuse scoped ownership, revision history, and worker acceptance receipts. Pin a verified recovery point before changes. |
| A6 Owner interaction | Partial | Extend the charter's autonomous work and release boundaries to the explicitly reserved owner roles. |
| A7 Evidence-based reports | Partial | Reuse existing completion and evidence states. Report net progress and regression evidence with participation needs. |
| B1 Reusable testing | Partial | Python unit and hosted regression checks run today. Pilot simulated inputs and select browser tools for the app's existing stack where useful. |
| B2 Project state | Partial | Reuse Git-backed project and task state, blockers, and receipts. Add dependency-aware progression and refine evidence-backed resumption. |
| B3 Context retrieval | Partial | Existing records support targeted reads. Evaluate a compact, task-specific resumption view using those records. |
| B4 Expanded PASS | Partial and new | Existing continue, pause, and status behavior is verified. Expanded names and intent selectors are reviewed below. |
| B5 Codex | Partial | Codex supports the current development workflow. One scoped Work background launch is verified. Keep Python, Git, and GitHub Actions usable independently. Measure limits and access before requiring an integration. |
| B6 Efficiency measurement | New | Use observable interventions, repeats, failures, recoveries, and measured coverage from existing records. |
| Voice Perio candidate | New | Add simulated regression as a candidate under M9. Record physical and clinical evidence separately. |
| Group C | Deferred | Reconsider each item against operational need, maintenance burden, and expected return. |

### PASS command compatibility

These names describe PACE operations. Activation of any future background
execution uses the configured executor and its own authorization. Existing
`PASS`, `PASS ON`, and `PASS OFF` retain their meaning.

| Name | Evaluation |
| --- | --- |
| PASS | Existing continuation of authorized work. The controller's `pass` and `pass-on` enable the next cycle. |
| STATUS | Existing read-only `summary`, `status`, and `pass-status` cover counts, task details, and run mode. |
| HOLD | Proposed shortcut for a safe checkpoint followed by the existing pause behavior. Use `PASS OFF` today. |
| PASS AUTO | Proposed constrained progression for approved work. Validate execution limits and recovery in M8 before adding a command. |
| PASS ECO | Proposed preference for reduced work. Resource rules apply now. Automatic model or resource allocation remains a later evaluation. |
| PASS DEBUG | Proposed task intent for reproduction, diagnosis, repair, and regression. Apply the existing QA flow. |
| PASS VERIFY | Proposed task intent for evidence and regression checks. Current validation uses the existing controller and test workflows. |
| PASS RELEASE | Proposed task intent to prepare and verify a release within approvals. Owner release authorization still applies. |
