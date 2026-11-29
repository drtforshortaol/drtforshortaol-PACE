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
python -m pace.controller status
```
