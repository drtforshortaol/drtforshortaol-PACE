# PACE master specification

Version 1.1 · November 29, 2026

PACE, the Project Automation & Coordination Engine, coordinates the work needed to take an approved project from research and architecture through a verified, recoverable release. It maximizes net progress by reducing regressions, repeated work, architectural drift, avoidable spending, and demands on the owner. At each cycle, identify what blocks the next usable release, choose the task that most reduces that gap, and check whether the completed work advanced the release.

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

The controller defines acceptance criteria, scopes work, checks integration, resolves conflicts, and records results. When feasible, use two independent workers with isolated branches. Worker A can investigate requirements and evidence. Worker B can implement interfaces and test them. Assignments are flexible, and one worker is appropriate where dependencies, scope, or resources warrant it. The controller coordinates any overlapping changes. Protect production baselines and check whether a development branch is stale before integrating data or code.

Revise the charter when experience shows a gap. Keep implementation details in their owning records and document changes in version control.

## Development lifecycle

1. Define purpose and essential requirements. Brainstorm approaches with the owner when needed, then translate decisions into acceptance criteria.
2. Look for reusable Building Blocks. Conduct representative research and preserve the evidence. Confirm readiness after essential research and before substantial development. Research can continue alongside implementation after that gate. Prove high-risk capabilities with a small, non-destructive test, and retain fallback workflows where integration may be blocked.
3. Establish data relationships and architecture. Assemble an early reviewable prototype once the essential facts and interfaces are understood. Expand it in independently testable slices.
4. Assign work by scope and record the assignment ID, branch or workspace, permitted files and modules, deliverable, acceptance criteria, required tests, and completion status. Check freshness and reconcile changes against production data before integration.
5. Verify components, affected dependencies, and complete workflows. Exercise each required output and control, including copying, printing, navigation, links, or offline behavior where applicable. Record automated, browser, and real-device evidence at the level actually obtained. Preserve approved behavior and wording. Investigate recurring failures at their source.
6. Keep recoverable checkpoints. Integrate validated work, publish within authorization, verify the deployment, and archive the release. Record reusable lessons and advance to the next approved milestone.

Use synthetic data during feasibility testing where real-user records create privacy risk. For software integrations, respect organizational controls and use supported workflows or approved alternatives.

## Research verification

RDE records a scoped claim or observation with permanent finding and subject IDs, provenance, collection time, supporting evidence, and verification status. A reviewer can document approval and source quality, retain prior versions, and distinguish provisional descriptions from verified findings. Use explicit statuses for incomplete research and preserve meaningful distinctions between unknown, verified absence, and inapplicable data. Keep scientific relationships and references intact when presenting educational content. Validate the structure of research submissions at the interface. Independent evidence review establishes what a submission actually proves.

## Building Blocks

Use the universal name **Building Blocks** in PACE. Existing MBA Building Blocks records retain their source name and identity. Before implementing new functionality, consult the authorized `building-blocks/registry.json`. Evaluate approval, fit, version compatibility, and dependencies. Reuse suitable components, and register newly developed reusable components after validation. If the registry cannot be located, record the locations checked and keep any candidate records provisional until their authoritative home is verified.

## Evidence and reporting

Record proposed, planned, implemented, committed, tested, validated, published, deployment verified, owner tested, and archived outcomes separately. Tie each claim to a sufficiently specific record such as a commit, a test run, a deployment check, or an owner review. Task status in the prototype is a separate lifecycle. Completing a task requires evidence appropriate to its acceptance criteria.

GitHub holds the milestone and criteria, task and worker state, branches and revisions, test results and validation evidence, blockers and next actions, lessons, architecture decisions, releases, and owner approvals. At handoff, record the current status and next action in the repository. End each development session with a brief completion report. Identify percentages as estimates until operational acceptance gates can support a measured percentage.

## Operational execution target

Run a GitHub-based controller with persistent state across sessions and isolated workers. Prefer event-driven progression and investigate a scheduling fallback around 30 minutes where useful. Each cycle should be scoped, recoverable, and safe to repeat. Deterministic CI and task assignment, AI worker execution, and actual deployment each require their own evidence.

Evaluate existing coding agents before building a custom controller integration. Evaluate GitHub Actions and APIs and authorized agent integrations for authentication, permissions, limits, cost, and existing-subscription options. Verify any claimed unattended execution with a real run and retained state. Keep paid services disabled until separately authorized. Progress to release after validating the pilot end to end and obtaining the required release authorization.
