"""AGE validation for the declared module dependency graph."""

from graphlib import CycleError, TopologicalSorter


def validate_dependencies(modules):
    if not isinstance(modules, dict):
        raise ValueError("modules must be an object")

    graph = {}
    for name, module in modules.items():
        dependencies = module.get("depends_on") if isinstance(module, dict) else None
        if not isinstance(dependencies, list) or any(not isinstance(item, str) for item in dependencies):
            raise ValueError(f"{name}: depends_on must be a list of module names")
        if len(dependencies) != len(set(dependencies)):
            raise ValueError(f"{name}: duplicate dependency")
        unknown = sorted(set(dependencies) - modules.keys())
        if unknown:
            raise ValueError(f"{name}: unknown dependencies: {', '.join(unknown)}")
        graph[name] = dependencies

    try:
        TopologicalSorter(graph).prepare()
    except CycleError as exc:
        raise ValueError("module dependency cycle: " + " -> ".join(exc.args[1])) from exc
