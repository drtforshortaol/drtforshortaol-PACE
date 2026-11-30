# PACE master specification

Version 1.2 · November 29, 2026 · Incorporates PACE-EE v1.0

PACE, the Project Automation & Coordination Engine, coordinates the work needed to take an approved project from research and architecture through a verified, recoverable release. The Net Progress principle calls for maximum useful, verified output with minimum computation, owner involvement, and unnecessary complexity. Reduce regressions, repeated work, architectural drift, and avoidable spending. At each cycle, identify what blocks the next usable release, choose the task that most reduces that gap, and check whether the completed work advanced the release.

The [amendment history](amendments.md) records sources and adoption decisions. The [development state](../state/development.md) records what the implementation has demonstrated and where to resume. The [lessons register](lessons.md) preserves observations for future projects.

## Responsibilities and interfaces

| System | Authority and responsibility |
| --- | --- |
| PACE controller | Owns project objectives, milestone criteria, the task queue, assignments, integration, verification, checkpoints, and release records. |
| PASS | Governs progression through approved work and publishes only within the release authorization. |
| RDE | Owns research acquisition, source attribution, claims and supporting evidence, verification status, scoped completion, and historical findings. |
| AGE | Owns the architecture model, component identifiers and ownership, dependencies, relationships, interface contracts, and compliance checks. |
| Building Blocks | Supplies versioned reusable components, their validation and compatibility records, and dependencies. |
| SEE | Optionally explores software and documents its functions, workflows, and instructions through authorized interfaces. |

RDE and AGE are independently usable and exchange structured outputs through defined contracts. Research can proceed separately from application changes. Keep permanent IDs for findings, entities, components, and tasks, and link shared records at their authoritative source. Choose relational data, spreadsheet-compatible editing, arrays, and JSON according to the exchange or editing need.

AGE models Global → Sub-global → Sub-sub-global → Component. Give each component a clear owner and each data element one authoritative source. Store authoritative data independently of its presentation. Parents use defined interfaces when operating on children. Children and siblings use approved interfaces when requesting changes to another component's state. Declare dependencies, reject cycles, and preserve stable IDs across implementation changes. AGE automation should enforce these rules as the relevant checks land.

## PASS operating charter

PASS means **Publish · Archive · Ship · Start Next**. It is on by default for approved development. `PASS` and `PASS ON` continue approved work. `PASS OFF` suspends autonomous progression. Background execution requires a configured execution service.

Resolve routine obstacles independently. Ask for essential information, access, or authorization. Obtain explicit owner approval for production changes, destructive actions, major architecture changes, and new paid services. Release only through authorized workflows, verify actual deployment, archive a recoverable version, and advance to the next approved task. Verify scientific claims, prefer original text and illustrations, replace questionable assets, and respect copyright, privacy, and confidentiality. Keep credentials, patient identifiers, and other restricted material out of public repositories and URLs.

The Controller defines acceptance criteria, scopes work, resolves conflicts, and records integration and release decisions. Research/Validation gathers evidence, investigates defects, and independently verifies Development results when execution capabilities permit. Development implements scoped changes and runs the relevant checks. Prefer isolated branches or workspaces for independent work. Worker A and Worker B can take either assignment as appropriate. Use one worker where dependencies, scope, or resources warrant it. The Controller coordinates overlap and checks branch freshness before integration.

Reserve owner participation for professional or clinical judgment, product and design preferences, essential physical testing, required permissions, significant unresolved decisions, and final acceptance. Routine research, coding, debugging, and verification proceed within the approved scope.

### Resource and context management

Match analysis and testing depth to complexity and risk. Start from verified evidence and suitable Building Blocks, refresh evidence when it can change the decision, and batch related reads and changes when practical. Keep routine updates concise. Recommend a ChatGPT mode when it materially helps the task. Claim automatic model selection only when it has been technically demonstrated.

Use conversations as replaceable workspaces. Resume from the current [development state](../state/development.md), the task or decision involved, and the relevant portions of this specification. Prefer an incremental handoff naming the changed behavior, Git revision, evidence, remaining blocker, and next action. Reconcile older conversations with current approved decisions before applying them. Update the affected records and retain older revisions in Git.

Revise the charter when experience shows a gap. Keep implementation details in their owning records and document changes in version control.

## Development lifecycle

1. Define purpose and essential requirements. Brainstorm approaches with the owner when needed, then translate decisions into acceptance criteria.
2. Look for reusable Building Blocks. Conduct representative research and preserve the evidence. Confirm readiness after essential research and before substantial development. Research can continue alongside implementation after that gate. Prove high-risk capabilities with a small, non-destructive test, and retain fallback workflows where integration may be blocked.
3. Establish data relationships and architecture. Assemble an early reviewable prototype once the essential facts and interfaces are understood. Expand it in independently testable slices.
4. Assign work by scope and record the assignment ID, branch or workspace, permitted files and modules, deliverable, acceptance criteria, required tests, and completion status. Check freshness and reconcile changes against production data before integration.
5. Pin a known-good Git checkpoint before changing approved behavior. Keep edits within scope, preserve existing features and designs, and check compatibility at integration.
6. Apply the quality gates below, publish within authorization, archive the verified revision, and advance to the next approved milestone.

### Quality gates

1. Document intended behavior and the acceptance criteria.
2. Reproduce a reported defect when technically possible and record the conditions or the limitation.
3. Establish the underlying cause before changing behavior. Identify remaining uncertainty if the evidence is incomplete.
4. Implement a scoped correction.
5. Verify the correction with appropriate tests.
6. Run regression checks for approved behavior and affected dependencies. Exercise required user workflows and outputs where applicable.
7. Verify the deployed review version against its expected revision and behavior when the project has a deployment target. Record the target and evidence.
8. Release the verified version for owner evaluation within the applicable authorization.

Scale the work to risk and complexity. Research/Validation independently checks Development evidence when feasible and returns a failed check to Development for correction. Involve the owner when a required judgment, access, or physical check is genuinely needed. Record simulated, browser, device, and integration evidence separately. Use simulated checks to narrow defects before asking the owner to run essential physical or clinical tests.

Use synthetic data during feasibility testing where real-user records create privacy risk. For software integrations, respect organizational controls and use supported workflows or approved alternatives.

## Research verification

RDE records a scoped claim or observation with permanent finding and subject IDs, provenance, collection time, supporting evidence, and verification status. A reviewer can document approval and source quality, retain prior versions, and distinguish provisional descriptions from verified findings. Use explicit statuses for incomplete research and preserve meaningful distinctions between unknown, verified absence, and inapplicable data. Keep scientific relationships and references intact when presenting educational content. Validate the structure of research submissions at the interface. Independent evidence review establishes what a submission actually proves.

## Building Blocks

Use the universal name **Building Blocks** in PACE. Existing MBA Building Blocks records retain their source name and identity. Before implementing new functionality, consult the authorized `building-blocks/registry.json`. Evaluate approval, fit, version compatibility, and dependencies. Reuse suitable components, and register newly developed reusable components after validation. If the registry cannot be located, record the locations checked and keep any candidate records provisional until their authoritative home is verified.

## Evidence and reporting

Record proposed, planned, implemented, committed, tested, validated, published, deployment verified, owner tested, and archived outcomes separately. Tie each claim to a sufficiently specific record such as a commit, a test run, a deployment check, or an owner review. Task status in the prototype is a separate lifecycle. Completing a task requires evidence appropriate to its acceptance criteria.

GitHub is the authoritative development record. The specification holds purpose, requirements, and operating instructions. The amendment history records approved decisions. The development state and task queue hold milestones, work, blockers, and resumption points. Git history, test suites, hosted runs, and the lessons register hold version and validation evidence. Use these records for incremental handoffs and update the relevant records after each session.

End each development session with a brief report covering net progress, verified changes, testing and regressions, blockers, required owner participation, and progress toward operational completion. Label percentages as estimates until the acceptance gates support a measured figure. Use available evidence for owner interventions, repeated research, recurring defects, regressions, rework, milestone and handoff outcomes, and any measured test coverage. Treat unverified completion claims as corrections to make in the record. Use documented usage figures when available.

## Operational execution target

Run a GitHub-based controller with persistent state across sessions and isolated workers. Prefer event-driven progression and investigate a scheduling fallback around 30 minutes where useful. Each cycle should be scoped, recoverable, and safe to repeat. Deterministic CI and task assignment, AI worker execution, and actual deployment each require their own evidence.

Evaluate existing coding agents before building a custom controller integration. Evaluate GitHub Actions and APIs and authorized agent integrations for authentication, permissions, limits, cost, and existing-subscription options. Verify any claimed unattended execution with a real run and retained state. Keep paid services disabled until separately authorized. Progress to release after validating the pilot end to end and obtaining the required release authorization.

### Self-development and scope boundaries

Apply each working PACE capability to PACE construction. Verify its usefulness,
record a deficiency where observed, refine the capability, and use it in the
next cycle. The development state assigns deferred capabilities to the backlog.
Personal ChatGPT Projects, everyday reasoning-mode choices, conversation and
reference organization, subscription and usage decisions, and general
nondevelopment activity are outside this initial PACE scope.
