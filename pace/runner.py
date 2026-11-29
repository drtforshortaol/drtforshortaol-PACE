"""Plan one PACE cycle and verify worker receipts without changing the queue."""

import argparse
import json
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from subprocess import TimeoutExpired

from . import workers
from .controller import ROOT, cycle, pass_enabled, validate
from .storage import load, write_json


def plan_run(repo, state_dir):
    snapshot = (state_dir / "tasks.json").read_bytes()
    tasks = json.loads(snapshot.decode("utf-8"))
    config = load(ROOT / "config/project.json")

    enabled = pass_enabled(state_dir / "pass.json")
    revision = workers.git(repo, "rev-parse", "--verify", "HEAD^{commit}").stdout.decode("ascii").strip()
    plan = proposed_tasks = None
    assignments = []
    receipts = []

    if enabled:
        proposed_tasks = deepcopy(tasks)
        counts = cycle(config, proposed_tasks)
        assignments = [
            {"id": after["id"], "worker": after["worker"]}
            for before, after in zip(tasks, proposed_tasks, strict=True)
            if before["status"] == "ready" and after["status"] == "assigned"
        ]
        plan = {"before": counts["before"], "after": counts["after"], "assignments": assignments}
        receipts = [workers.verify_accepted_result(repo, task) for task in tasks if "worker_result" in task]
    else:
        validate(config, tasks)

    return {
        "schema_version": "1.0",
        "executor": "deterministic",
        "input_commit": revision,
        "task_snapshot_sha256": sha256(snapshot).hexdigest(),
        "pass_enabled": enabled,
        "plan": plan,
        "proposed_tasks": proposed_tasks,
        "planned_assignment_count": len(assignments),
        "verified_receipt_count": len(receipts),
        "verified_receipts": receipts,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--repo", type=Path, default=ROOT, help="Git checkout used to verify worker receipts")
    parser.add_argument("--state-dir", type=Path, default=ROOT / "state", help="Directory holding tasks.json and pass.json")
    args = parser.parse_args()

    try:
        output = args.output.resolve()
        protected = [args.state_dir, ROOT / "state", ROOT / "config", args.repo / "state", args.repo / "config"]
        if any(output.is_relative_to(path.resolve()) for path in protected):
            raise ValueError("report output must be outside PACE state and configuration directories")
        report = plan_run(args.repo, args.state_dir)
        write_json(output, report)
    except (AssertionError, KeyError, OSError, TimeoutExpired, TypeError, ValueError) as exc:
        parser.error(str(exc))

    summary_keys = ("input_commit", "pass_enabled", "planned_assignment_count", "verified_receipt_count")
    print(json.dumps({key: report[key] for key in summary_keys}, indent=2))


if __name__ == "__main__":
    main()
