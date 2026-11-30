# PACE

Project Automation & Coordination Engine coordinates research, architecture, implementation, testing, and releases. The v0.1 controller assigns scoped tasks, persists JSON state, checks ownership and overlap, and records task outcomes with evidence. The development branch includes accepted results from isolated workers and a one-time background pilot.

- [Master specification and PASS charter](docs/specification.md)
- [Amendment history](docs/amendments.md)
- [Lessons register](docs/lessons.md)
- [Current checkpoint and next action](state/development.md#current-checkpoint)

Run validation from the repository root with Python 3.12.

```sh
python -m unittest discover -s tests -v
python -m pace.controller validate
python -m pace.controller summary
python -m pace.controller status
```

Use `--state-dir PATH` with a directory containing its own `tasks.json`
to test a lifecycle without editing the pilot assignments. The `cycle`
command assigns ready tasks. Record a reviewed outcome with
`complete --task ID --evidence REFERENCE` or `fail --task ID --evidence REFERENCE`.

A task may list prerequisite task IDs in `depends_on`. The Controller assigns
it only after every prerequisite is complete with recorded evidence. A failed
or unfinished prerequisite keeps that task waiting while other eligible work can
continue. Existing task records may omit `depends_on`.

`tasks.json` is the current snapshot. `reports.json` holds the last saved
cycle report. Use `summary` to read current counts from the task snapshot.
A cycle can regenerate the report from current tasks after a failed report write.

PASS starts enabled. Use `python -m pace.controller pass-status` to check
the mode and interruptions. Use `pass-off` to suspend assignments and
`pass-on` (or `pass`) to resume them on the next cycle. The controller
persists the switch in `pass.json` beside the task snapshot. A task can
declare `"blocked_on": "information"`, `"authorization"`, or `"access"`.
Clear the field after the requirement is met. Other eligible tasks can
continue.

To check a JSON array of RDE records using the existing exchange contract,
run `python -m pace.controller validate --findings PATH`. The check
validates structure, timestamps, and distinct finding IDs. Source review
establishes the factual validity of the evidence.

AGE checks declared module dependencies and hierarchical ownership. The
controller grants assignments only when the worker, module, and path match the
configured scope. The [development record](state/development.md#m7-worker-evidence) links the accepted pilot work.

Record a review or correction from a JSON event file with the following command.

```sh
python -m pace.controller record-review --findings PATH --review-event EVENT
```

The event fields are defined in the [RDE contract](research/contract.v0.1.json).
The operation appends to the matching finding in PATH and preserves the original
source, evidence, and earlier events. Submitting the identical event ID and
content again leaves the file unchanged. The result reports the current review
status derived from the history.

## Building Blocks

Check the [registry](building-blocks/registry.json) before developing a component.
Find records for an exact consumer compatibility target and register a validated
candidate from a JSON file.

```sh
python -m pace.building_blocks find --target pace-v0.1
python -m pace.building_blocks register --component PATH
python -m pace.building_blocks validate
```

Use `--registry PATH` before the command to read a different registry. Candidate
records need an ID, version, source, validation reference, `status` of
`candidate`, consumer targets in `compatible_with`, and a `dependencies` array.
Each dependency references an exact component ID and version. Register
dependencies before their consumers. Discovery marks a match reusable only
when the registry, component, and all of its compatible dependencies have
recorded approvals. The PACE development registry is provisional.

## Worker contracts

Issue a contract for an assigned task with a full base commit and one or more
required check names. The task ID determines the worker branch. Give the
worker a separate Git worktree based on the pinned commit.

```sh
python -m pace.workers issue --task EATERY-R01 --base BASE_SHA --check source-review
python -m pace.workers verify --task EATERY-R01
python -m pace.workers accept --task EATERY-R01 --integration INTEGRATION_SHA --checked source-review=REFERENCE
```

Verify checks the local branch's ancestry and each commit's changed paths.
After reviewing the deliverable, integrate the worker commit into the
development branch. Accept requires the same worker content in that
integration commit and a reference for every required check. It records the
branch, commit, check references, and completion in the task snapshot.
Use a local tracking branch when verifying a worker branch fetched from GitHub.
The Controller records integration and acceptance.

Add `--advance` to `accept` to run one assignment cycle after a new acceptance.
PACE saves the receipt and any resulting assignments together in `tasks.json`.
PASS OFF still allows reviewed results to be recorded and pauses assignments.
A replay returns the saved receipt with a `null` cycle. With `--advance`, the
response contains `receipt` and `cycle`. The original command returns the
receipt directly.

## Development-branch controller runs

A push to the PACE development branch starts a deterministic GitHub Actions
run. It reads the committed task snapshot and PASS mode, computes any proposed
assignments, and rechecks accepted worker results against their pinned Git
commits. The run publishes a JSON receipt as a GitHub Actions artifact. Each
receipt records the input commit and task snapshot digest so it can be compared
with a later checkout.

Reproduce the same run locally from a full Git checkout.

```sh
python -m pace.runner --output /tmp/pace-controller-receipt.json
```

Use PASS OFF in the committed state to suspend execution. The output is a
reviewable proposal. The tracked queue remains the authority for task state,
and the controller accepts worker results after review. A one-time ChatGPT Work
pilot verified a scoped unattended launch. See the [development record](state/development.md#verified-background-worker-pilot).
