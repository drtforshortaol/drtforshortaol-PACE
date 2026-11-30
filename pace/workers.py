"""Issue contracts and accept reviewed work from isolated Git branches."""

import argparse
import json
import re
import subprocess
from contextlib import nullcontext
from pathlib import Path

from .controller import ROOT, cycle, pass_enabled, require, validate
from .storage import load, task_lock, write_json

CONTRACT_FIELDS = ("id", "worker", "module", "scope", "acceptance")


def git(repo, *args, allow_difference=False):
    result = subprocess.run(
        ["git", "--no-replace-objects", "-C", str(repo), *args],
        capture_output=True, check=False, timeout=30,
    )
    if result.returncode == 0 or (allow_difference and result.returncode == 1):
        return result
    raise ValueError(result.stderr.decode("utf-8", errors="replace").strip() or "Git command failed")


def commit_id(repo, value):
    if not isinstance(value, str) or not re.fullmatch(r"(?:[0-9a-f]{40}|[0-9a-f]{64})", value):
        raise ValueError("a full Git commit ID is required")
    resolved = git(repo, "rev-parse", "--verify", value + "^{commit}").stdout.decode().strip()
    if resolved != value:
        raise ValueError("Git ID must refer directly to a commit")
    return resolved


def branch_name(task_id):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", task_id):
        raise ValueError("task ID cannot be used as a worker branch name")
    return "workers/" + task_id


def is_ancestor(repo, before, after):
    return git(repo, "merge-base", "--is-ancestor", before, after, allow_difference=True).returncode == 0


def task_binding(task):
    return {field: task[field] for field in CONTRACT_FIELDS}


def validate_check_names(checks):
    if not isinstance(checks, list) or not checks or any(
        not isinstance(item, str) or not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", item) for item in checks
    ) or len(set(checks)) != len(checks):
        raise ValueError("provide distinct required check names")


def issue_contract(repo, task, base, checks):
    if task["status"] != "assigned" or task.get("blocked_on"):
        raise ValueError("worker contract requires an unblocked assigned task")
    validate_check_names(checks)
    base = commit_id(repo, base)
    if not is_ancestor(repo, base, "HEAD"):
        raise ValueError("contract base must be in the current checkout history")
    contract = {
        "version": "1.0",
        **task_binding(task),
        "branch": branch_name(task["id"]),
        "base": base,
        "required_checks": list(checks),
    }
    if task.get("worker_contract", contract) != contract:
        raise ValueError("task already has a different worker contract")
    task["worker_contract"] = contract
    return contract


def scope_changed(repo, first, second, scope):
    result = git(
        repo, "diff", "--no-ext-diff", "--quiet", first, second,
        "--", ":(literal)" + scope.rstrip("/"), allow_difference=True,
    )
    return result.returncode == 1


def assigned_contract(task):
    contract = task.get("worker_contract")
    if not isinstance(contract, dict) or contract.get("version") != "1.0" or any(
        contract.get(field) != task[field] for field in CONTRACT_FIELDS
    ):
        raise ValueError("task requires a matching worker contract")
    branch = branch_name(task["id"])
    if contract.get("branch") != branch:
        raise ValueError("contract branch does not match the task")
    validate_check_names(contract.get("required_checks"))
    return contract


def verify_branch(repo, task):
    contract = assigned_contract(task)
    branch = contract["branch"]
    head = git(repo, "rev-parse", "--verify", f"refs/heads/{branch}^{{commit}}").stdout.decode().strip()
    return _verify_head(repo, contract, head)


def _verify_head(repo, contract, head):
    base = commit_id(repo, contract.get("base"))
    head = commit_id(repo, head)
    if head == base or not is_ancestor(repo, base, head):
        raise ValueError("worker branch must advance from the pinned base")
    if git(repo, "rev-list", "--min-parents=2", f"{base}..{head}").stdout:
        raise ValueError("worker branch must contain only its own linear commits")

    scope = contract["scope"]
    paths = set()
    for commit in git(repo, "rev-list", f"{base}..{head}").stdout.decode().splitlines():
        raw = git(repo, "diff-tree", "--no-commit-id", "--name-only", "--no-renames", "-z", "-r", commit).stdout
        for path in raw.decode("utf-8").split("\0"):
            if not path:
                continue
            if not (path.startswith(scope) if scope.endswith("/") else path == scope):
                raise ValueError(f"worker changed a path outside its scope: {path}")
            paths.add(path)
    if not paths or not scope_changed(repo, base, head, scope):
        raise ValueError("worker branch has no deliverable changes")

    return {"task": contract["id"], "branch": contract["branch"], "base": base, "head": head, "paths": sorted(paths)}


def _verify_integration(repo, scope, head, integration):
    integration = commit_id(repo, integration)
    if not is_ancestor(repo, integration, "HEAD") or not is_ancestor(repo, head, integration):
        raise ValueError("worker result must be integrated in the current checkout history")
    if scope_changed(repo, head, integration, scope):
        raise ValueError("integration changed the reviewed worker scope")
    return integration


def verify_accepted_result(repo, task):
    """Recheck a stored acceptance using immutable Git revisions."""
    result = task.get("worker_result")
    if task.get("status") != "completed" or not isinstance(result, dict):
        raise ValueError("task requires a completed worker result")
    contract = assigned_contract(task)
    checks = result.get("checks")
    if not isinstance(checks, dict) or checks.keys() != set(contract["required_checks"]) or any(
        not isinstance(reference, str) or not reference or reference != reference.strip()
        for reference in checks.values()
    ):
        raise ValueError("accepted result requires evidence for every required check")

    verified = _verify_head(repo, contract, result.get("head"))
    if any(result.get(field) != value for field, value in verified.items()):
        raise ValueError("accepted result does not match the worker history")
    integration = _verify_integration(repo, contract["scope"], verified["head"], result.get("integration"))
    if task.get("evidence") != f"Git integration {integration}":
        raise ValueError("task evidence does not match the accepted integration")
    return {**verified, "integration": integration, "checks": checks.copy()}


def check_references(values, required):
    evidence = {}
    for value in values:
        name, separator, reference = value.partition("=")
        if not separator or not reference.strip() or name in evidence:
            raise ValueError("checks must use distinct NAME=REFERENCE values")
        evidence[name] = reference.strip()
    if evidence.keys() != set(required):
        raise ValueError("provide evidence for every required check")
    return evidence


def accept_result(repo, task, integration, checked):
    result = task.get("worker_result")
    contract = assigned_contract(task)
    checks = check_references(checked, contract["required_checks"])
    if task["status"] == "completed" and result:
        if result["integration"] == integration and result["checks"] == checks:
            return result
        raise ValueError("task already has a different accepted result")
    if task["status"] != "assigned" or task.get("blocked_on"):
        raise ValueError("acceptance requires an unblocked assigned task")

    verified = verify_branch(repo, task)
    integration = _verify_integration(repo, task["scope"], verified["head"], integration)

    result = {**verified, "integration": integration, "checks": checks}
    task.update(status="completed", evidence=f"Git integration {integration}", worker_result=result)
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", type=Path, default=ROOT)
    parser.add_argument("--state-dir", type=Path, default=ROOT / "state")
    commands = parser.add_subparsers(dest="action", required=True)
    issue = commands.add_parser("issue")
    issue.add_argument("--base", required=True)
    issue.add_argument("--check", action="append", default=[], help="Required check name")
    verify = commands.add_parser("verify")
    accept = commands.add_parser("accept")
    accept.add_argument("--integration", required=True, help="Git commit containing the reviewed worker branch")
    accept.add_argument("--checked", action="append", default=[], help="Check evidence as NAME=REFERENCE")
    accept.add_argument("--advance", action="store_true", help="Run one assignment cycle after a new acceptance")
    for command in (issue, verify, accept):
        command.add_argument("--task", required=True)
    args = parser.parse_args()
    path = args.state_dir / "tasks.json"

    try:
        with task_lock(path) if args.action != "verify" else nullcontext():
            config = load(ROOT / "config/project.json")
            tasks = load(path)
            validate(config, tasks)
            task = next((task for task in tasks if task["id"] == args.task), None)
            require(task is not None, "unknown task")
            before = task.copy()
            pass_path = args.state_dir / "pass.json"
            if args.action == "issue":
                require(pass_enabled(pass_path), "PASS is off")
                result = issue_contract(args.repo, task, args.base, args.check)
            elif args.action == "verify":
                result = verify_branch(args.repo, task)
            else:
                result = accept_result(args.repo, task, args.integration, args.checked)
                if args.advance:
                    advancement = None
                    if task != before:
                        advancement = cycle(config, tasks, enabled=pass_enabled(pass_path))
                    result = {"receipt": result, "cycle": advancement}
            if task != before:
                validate(config, tasks)
                write_json(path, tasks)
    except (AssertionError, OSError, ValueError, subprocess.TimeoutExpired) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
