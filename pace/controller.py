"""PACE v0.1: deterministic task assignment, not autonomous AI execution."""
import argparse
import json
import os
import sys
from contextlib import contextmanager, nullcontext
from pathlib import Path
from stat import S_IMODE
from tempfile import NamedTemporaryFile

if __package__:
    from .age import validate_architecture, validate_scope, validate_task_scope
    from .rde import current_status, record_review, validate_finding, validate_findings
else:
    from age import validate_architecture, validate_scope, validate_task_scope
    from rde import current_status, record_review, validate_finding, validate_findings

if os.name == "nt":
    import msvcrt
else:
    import fcntl

ROOT = Path(__file__).resolve().parents[1]
TASK_STATUSES = ("ready", "assigned", "completed", "failed")
INTERRUPTION_REASONS = ("information", "authorization", "access")
PASS_CHANGES = {"pass": True, "pass-on": True, "pass-off": False}

def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


@contextmanager
def task_lock(path):
    """Lock a stable file even as the task snapshot is replaced."""
    with path.with_name(".tasks.lock").open("a+b") as lock:
        if os.name == "nt":
            msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
        else:
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
        yield


def write_json(path, value):
    """Keep the previous complete snapshot until the new one is on disk."""
    file = NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=path.parent, prefix=".pace-", suffix=".tmp", delete=False,
    )
    temporary = Path(file.name)
    try:
        with file:
            try:
                temporary.chmod(S_IMODE(path.stat().st_mode))
            except FileNotFoundError:
                pass
            json.dump(value, file, indent=2)
            file.write("\n")
            file.flush()
            os.fsync(file.fileno())
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)

    if os.name == "posix":
        directory = os.open(path.parent, os.O_RDONLY)
        try:
            os.fsync(directory)
        finally:
            os.close(directory)


def task_counts(tasks):
    return {status: sum(task["status"] == status for task in tasks) for status in TASK_STATUSES}


def task_assignments(tasks):
    return [
        {"id": task["id"], "worker": task["worker"]}
        for task in tasks if task["status"] == "assigned"
    ]


def pass_enabled(path):
    try:
        state = load(path)
    except FileNotFoundError:
        return True
    if not isinstance(state, dict) or not isinstance(state.get("enabled"), bool):
        raise ValueError("pass.json must contain a boolean enabled value")
    return state["enabled"]


def pass_status(enabled, tasks):
    return {
        "enabled": enabled,
        "interruptions": [
            {"id": task["id"], "reason": task["blocked_on"]}
            for task in tasks
            if task["status"] in ("ready", "assigned") and task.get("blocked_on")
        ],
    }


def within(path, prefix):
    prefix = prefix.rstrip("/")
    return path.rstrip("/") == prefix or path.startswith(prefix + "/")


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def validate(config, tasks):
    require(config["production_writes_allowed"] is False, "prototype allows development only")
    require(len({t["id"] for t in tasks}) == len(tasks), "duplicate IDs")
    ownership = load(ROOT / "config/ownership.json")
    validate_architecture(config["modules"], ownership)
    active = []
    for task in tasks:
        status, scope = task["status"], task["scope"]
        require(status in TASK_STATUSES, "invalid task status")
        require(task["module"] in config["modules"], "unknown task module")
        worker = task["preferred_worker"] if status == "ready" else task["worker"]
        try:
            if worker or status in ("ready", "assigned"):
                require(worker in config["workers"], "unknown task worker")
                validate_task_scope(task["module"], worker, scope, ownership)
            else:
                validate_scope(scope)
        except ValueError as exc:
            raise AssertionError(str(exc)) from exc
        blocked_on = task.get("blocked_on")
        require(blocked_on is None or blocked_on in INTERRUPTION_REASONS, "unknown interruption reason")
        if status == "completed":
            require(task.get("evidence"), "completed tasks require evidence")
        if status == "assigned":
            require(
                all(not within(scope, other) and not within(other, scope) for other in active),
                "scope overlap",
            )
            active.append(scope)
    return True


def cycle(config, tasks, *, enabled=True):
    validate(config, tasks)
    before = task_counts(tasks)
    if not enabled:
        return {
            "before": before,
            "after": before.copy(),
            "assignments": task_assignments(tasks),
            "note": "PASS is off. Assignment suspended.",
        }
    occupied = {t["worker"] for t in tasks if t["status"] == "assigned"}
    for worker in config["workers"]:
        if worker in occupied:
            continue
        candidates = sorted(
            (
                task for task in tasks
                if task["status"] == "ready" and task["preferred_worker"] == worker and not task.get("blocked_on")
            ),
            key=lambda task: (-task["priority"], task["id"]),
        )
        for t in candidates:
            if any(within(t["scope"], a["scope"]) or within(a["scope"], t["scope"]) for a in tasks if a["status"] == "assigned"):
                continue
            t["worker"], t["status"] = worker, "assigned"
            break
    validate(config, tasks)
    return {
        "before": before,
        "after": task_counts(tasks),
        "assignments": task_assignments(tasks),
        "note": "Assignments only; no agents executed.",
    }

def transition(config, tasks, task_id, outcome, evidence):
    """Record a validated result without changing unrelated tasks."""
    if outcome not in ("completed", "failed"):
        raise ValueError("invalid outcome")
    if not isinstance(evidence, str) or not evidence.strip():
        raise ValueError("nonempty evidence required")
    task = next((t for t in tasks if t["id"] == task_id and t["status"] == "assigned"), None)
    if task is None:
        raise ValueError("task must be assigned")
    task["status"] = outcome
    task["evidence"] = evidence.strip()
    validate(config, tasks)
    return {"id": task_id, "status": outcome, "evidence": task["evidence"]}


def save_review(findings_path, event_path, contract):
    event = load(event_path)
    if not isinstance(event, dict) or not event.get("finding_id"):
        raise ValueError("review event must include a finding_id")

    findings_path = findings_path.resolve(strict=True)
    with task_lock(findings_path):
        findings = load(findings_path)
        validate_findings(findings, contract)
        index = next(
            (index for index, finding in enumerate(findings) if finding["finding_id"] == event["finding_id"]),
            None,
        )
        if index is None:
            raise ValueError(f"unknown finding ID: {event['finding_id']}")

        original = findings[index]
        updated = record_review(original, event, contract)
        if updated != original:
            findings[index] = updated
            validate_findings(findings, contract)
            write_json(findings_path, findings)

    return {
        "finding_id": updated["finding_id"],
        "event_id": event["event_id"],
        "current_status": current_status(updated),
        "appended": updated != original,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "action",
        choices=["cycle", "status", "summary", "validate", "complete", "fail", *PASS_CHANGES, "pass-status", "record-review"],
    )
    parser.add_argument("--task")
    parser.add_argument("--evidence")
    parser.add_argument(
        "--state-dir", type=Path, default=ROOT / "state", help="Directory holding tasks.json",
    )
    parser.add_argument("--findings", type=Path, help="Research findings JSON array")
    parser.add_argument("--review-event", type=Path, help="JSON event to append to a finding")
    args = parser.parse_args()
    if args.action == "record-review":
        if args.findings is None or args.review_event is None:
            parser.error("record-review requires --findings and --review-event")
        try:
            contract = load(ROOT / "research/contract.v0.1.json")
            result = save_review(args.findings, args.review_event, contract)
        except (OSError, ValueError) as exc:
            parser.error(str(exc))
        print(json.dumps(result, indent=2))
        return
    if args.review_event is not None:
        parser.error("--review-event requires record-review")
    if args.findings is not None and args.action != "validate":
        parser.error("--findings requires validate or record-review")
    config = load(ROOT / "config/project.json")
    path = args.state_dir / "tasks.json"
    pass_path = args.state_dir / "pass.json"
    uses_lock = args.action in ("cycle", "complete", "fail", *PASS_CHANGES)
    with task_lock(path) if uses_lock else nullcontext():
        tasks = load(path)
        try:
            validate(config, tasks)
            contract = load(ROOT / "research/contract.v0.1.json")
            validate_finding(load(ROOT / "research/example-finding.json"), contract)
            if args.findings is not None:
                validate_findings(load(args.findings), contract)
            if args.action in ("cycle", "pass-status", "validate"):
                enabled = pass_enabled(pass_path)
        except (AssertionError, OSError, ValueError) as exc:
            parser.error(str(exc))
        mutates_tasks = args.action in ("complete", "fail")
        if args.action == "cycle":
            result = cycle(config, tasks, enabled=enabled)
            mutates_tasks = enabled
        elif args.action in ("complete", "fail"):
            outcome = "completed" if args.action == "complete" else "failed"
            try:
                result = transition(config, tasks, args.task, outcome, args.evidence)
            except ValueError as exc:
                parser.error(str(exc))
        elif args.action in PASS_CHANGES:
            enabled = PASS_CHANGES[args.action]
            write_json(pass_path, {"enabled": enabled})
            result = pass_status(enabled, tasks)
        elif args.action == "pass-status":
            result = pass_status(enabled, tasks)
        elif args.action == "summary":
            result = {"counts": task_counts(tasks), "assignments": task_assignments(tasks)}
        elif args.action == "status":
            result = {"valid": True, "tasks": tasks}
        else:
            result = {"valid": True}

        if mutates_tasks:
            write_json(path, tasks)
        if args.action == "cycle" and mutates_tasks:
            # A report write failure cannot undo the committed task snapshot.
            try:
                write_json(args.state_dir / "reports.json", result)
            except OSError as exc:
                print(f"Tasks saved. Could not update the cycle report: {exc}", file=sys.stderr)
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
