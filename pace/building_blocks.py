"""Discover compatible Building Blocks and record reusable candidates."""

import argparse
import json
from graphlib import CycleError, TopologicalSorter
from pathlib import Path

from .storage import load, task_lock, write_json

REGISTRY = Path(__file__).resolve().parents[1] / "building-blocks/registry.json"


def component_key(record):
    if not isinstance(record, dict):
        raise ValueError("component reference must be an object")
    for field in ("id", "version"):
        value = record.get(field)
        if not isinstance(value, str) or not value or value != value.strip():
            raise ValueError(f"component {field} must be a nonempty string without surrounding whitespace")
    return record["id"], record["version"]


def validate_registry(registry):
    if not isinstance(registry, dict) or registry.get("schema_version") != "1.0":
        raise ValueError("unsupported Building Blocks registry schema")
    authority = registry.get("authority")
    if authority not in ("provisional", "approved"):
        raise ValueError("invalid Building Blocks registry authority")
    approval = registry.get("approval")
    if authority == "approved" and (not isinstance(approval, str) or not approval.strip()):
        raise ValueError("approved registry requires an approval reference")

    components = registry.get("components")
    if not isinstance(components, list):
        raise ValueError("components must be an array")
    index = {}
    graph = {}
    for record in components:
        key = component_key(record)
        if key in index:
            raise ValueError(f"duplicate component {key[0]} version {key[1]}")
        if record.get("status") not in ("candidate", "approved"):
            raise ValueError(f"{key[0]}: status must be candidate or approved")
        for field in ("source", "validation"):
            value = record.get(field)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{key[0]}: {field} reference is required")
        if record["status"] == "approved":
            approval = record.get("approval")
            if not isinstance(approval, str) or not approval.strip():
                raise ValueError(f"{key[0]}: approved components require an approval reference")
        targets = record.get("compatible_with")
        if not isinstance(targets, list) or not targets or any(
            not isinstance(item, str) or not item or item != item.strip() for item in targets
        ):
            raise ValueError(f"{key[0]}: compatible_with must list consumer targets")
        dependencies = record.get("dependencies")
        if not isinstance(dependencies, list):
            raise ValueError(f"{key[0]}: dependencies must be an array")
        index[key] = record
        graph[key] = [component_key(dependency) for dependency in dependencies]

    for key, dependencies in graph.items():
        if len(dependencies) != len(set(dependencies)):
            raise ValueError(f"{key[0]}: duplicate dependency")
        for dependency in dependencies:
            if dependency not in index:
                raise ValueError(f"{key[0]}: missing dependency {dependency[0]} version {dependency[1]}")

    try:
        order = tuple(TopologicalSorter(graph).static_order())
    except CycleError as exc:
        raise ValueError("circular Building Blocks dependencies") from exc
    return index, graph, order


def discover(registry, target):
    if not isinstance(target, str) or not target.strip():
        raise ValueError("discovery requires a consumer target")
    index, graph, order = validate_registry(registry)
    matches = []
    compatible = set()
    reusable = set()
    for key in order:
        record = index[key]
        dependencies = graph[key]
        if target not in record["compatible_with"] or any(item not in compatible for item in dependencies):
            continue
        compatible.add(key)
        if (
            registry["authority"] == "approved"
            and record["status"] == "approved"
            and all(item in reusable for item in dependencies)
        ):
            reusable.add(key)
        matches.append({**record, "reusable": key in reusable})
    return {"authority": registry["authority"], "target": target, "matches": matches}


def register_candidate(registry, record):
    index, _, _ = validate_registry(registry)
    key = component_key(record)
    if record.get("status") != "candidate":
        raise ValueError("registration accepts candidate components")
    if key in index:
        if index[key] == record:
            return registry
        raise ValueError(f"component {key[0]} version {key[1]} already exists")
    updated = {**registry, "components": [*registry["components"], record]}
    validate_registry(updated)
    return updated


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--registry", type=Path, default=REGISTRY)
    commands = parser.add_subparsers(dest="action", required=True)
    commands.add_parser("find").add_argument("--target", required=True, help="Consumer compatibility target")
    commands.add_parser("register").add_argument("--component", type=Path, required=True, help="JSON candidate record")
    commands.add_parser("validate")
    args = parser.parse_args()

    try:
        if args.action == "register":
            record = load(args.component)
            path = args.registry.resolve(strict=True)
            with task_lock(path):
                registry = load(path)
                updated = register_candidate(registry, record)
                if updated != registry:
                    write_json(path, updated)
            result = {"registered": updated != registry, "id": record["id"], "version": record["version"]}
        elif args.action == "find":
            result = discover(load(args.registry), args.target)
        else:
            validate_registry(load(args.registry))
            result = {"valid": True}
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
