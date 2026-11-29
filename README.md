# PACE

Project Automation & Coordination Engine coordinates research, architecture, implementation, testing, and releases. The v0.1 controller assigns scoped tasks, persists JSON state, checks ownership and overlap, and records task outcomes with evidence. Its two worker assignments are simulated.

- [Master specification and PASS charter](docs/specification.md)
- [Amendment history](docs/amendments.md)
- [Lessons register](docs/lessons.md)
- [Development state and next action](state/development.md)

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
