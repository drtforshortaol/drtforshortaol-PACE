"""PACE v0.1: deterministic task assignment, not autonomous AI execution."""
import argparse
import json
import os
import sys
from contextlib import contextmanager, nullcontext
from pathlib import Path
from stat import S_IMODE
from tempfile import NamedTemporaryFile

if os.name == "nt":
    import msvcrt
else:
    import fcntl

ROOT = Path(__file__).resolve().parents[1]
TASK_STATUSES = ("ready", "assigned", "completed", "failed")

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


def within(path, prefix):
    prefix = prefix.rstrip("/")
    return path.rstrip("/") == prefix or path.startswith(prefix + "/")

def validate(config, tasks):
    assert config["production_writes_allowed"] is False
    assert len({t["id"] for t in tasks}) == len(tasks), "duplicate IDs"
    ownership = load(ROOT / "config/ownership.json")
    active = []
    for t in tasks:
        assert t["status"] in TASK_STATUSES
        assert t["module"] in config["modules"]
        assert t["scope"] and not t["scope"].startswith("/") and ".." not in Path(t["scope"]).parts
        if t["worker"]:
            assert t["worker"] in config["workers"]
            assert any(within(t["scope"], p) for p in ownership["worker_" + t["worker"]])
        if t["status"] == "completed":
            assert t.get("evidence"), "completed tasks require evidence"
        if t["status"] == "assigned":
            assert all(not within(t["scope"], a["scope"]) and not within(a["scope"], t["scope"]) for a in active), "scope overlap"
            active.append(t)
    return True

def cycle(config, tasks):
    before = task_counts(tasks)
    occupied = {t["worker"] for t in tasks if t["status"] == "assigned"}
    for worker in config["workers"]:
        if worker in occupied:
            continue
        candidates = sorted((t for t in tasks if t["status"] == "ready" and t["preferred_worker"] == worker), key=lambda t: (-t["priority"], t["id"]))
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

def validate_finding(finding, contract):
    """Validate RDE exchange metadata without changing source evidence."""
    if not isinstance(finding, dict):
        raise ValueError("finding must be an object")
    missing = [key for key in contract["required"] if key not in finding]
    if missing:
        raise ValueError("missing fields: " + ", ".join(missing))
    if finding["status"] not in contract["statuses"]:
        raise ValueError("invalid research status")
    for key in ("finding_id", "subject_id", "scope", "collected_at", "evidence"):
        if not isinstance(finding[key], str) or not finding[key].strip():
            raise ValueError("invalid field: " + key)
    if not isinstance(finding["source"], dict) or not all(
        isinstance(finding["source"].get(key), str) and finding["source"][key].strip()
        for key in ("uri", "title")
    ):
        raise ValueError("source uri and title required")
    return True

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

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["cycle", "status", "summary", "validate", "complete", "fail"])
    parser.add_argument("--task")
    parser.add_argument("--evidence")
    parser.add_argument(
        "--state-dir", type=Path, default=ROOT / "state", help="Directory holding tasks.json",
    )
    args = parser.parse_args()
    config = load(ROOT / "config/project.json")
    path = args.state_dir / "tasks.json"
    mutates_tasks = args.action in ("cycle", "complete", "fail")
    with task_lock(path) if mutates_tasks else nullcontext():
        tasks = load(path)
        validate(config, tasks)
        assert validate_finding(load(ROOT / "research/example-finding.json"), load(ROOT / "research/contract.v0.1.json"))
        if args.action == "cycle":
            result = cycle(config, tasks)
        elif args.action in ("complete", "fail"):
            outcome = "completed" if args.action == "complete" else "failed"
            try:
                result = transition(config, tasks, args.task, outcome, args.evidence)
            except ValueError as exc:
                parser.error(str(exc))
        elif args.action == "summary":
            result = {"counts": task_counts(tasks), "assignments": task_assignments(tasks)}
        elif args.action == "status":
            result = {"valid": True, "tasks": tasks}
        else:
            result = {"valid": True}

        if mutates_tasks:
            write_json(path, tasks)
        if args.action == "cycle":
            # A report write failure cannot undo the committed task snapshot.
            try:
                write_json(args.state_dir / "reports.json", result)
            except OSError as exc:
                print(f"Tasks saved. Could not update the cycle report: {exc}", file=sys.stderr)
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
