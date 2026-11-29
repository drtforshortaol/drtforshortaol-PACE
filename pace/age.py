"""AGE validation for module dependencies, ownership, and worker scopes."""

from graphlib import CycleError, TopologicalSorter


def validate_dependencies(modules):
    if not isinstance(modules, dict):
        raise ValueError("modules must be an object")

    graph = {
        name: module.get("depends_on") if isinstance(module, dict) else None
        for name, module in modules.items()
    }
    validate_dependency_graph(graph, kind="module", names="module names")


def validate_dependency_graph(graph, *, kind, names):
    """Check declared dependencies against an explicit set of known nodes."""
    for name, dependencies in graph.items():
        if not isinstance(dependencies, list) or any(not isinstance(item, str) for item in dependencies):
            raise ValueError(f"{name}: depends_on must be a list of {names}")
        if len(dependencies) != len(set(dependencies)):
            raise ValueError(f"{name}: duplicate dependency")
        unknown = sorted(set(dependencies) - graph.keys())
        if unknown:
            raise ValueError(f"{name}: unknown dependencies: {', '.join(unknown)}")

    try:
        TopologicalSorter(graph).prepare()
    except CycleError as exc:
        raise ValueError(f"{kind} dependency cycle: " + " -> ".join(exc.args[1])) from exc


def validate_scope(scope):
    if (
        not isinstance(scope, str)
        or "\\" in scope
        or ":" in scope
        or "\x00" in scope
        or any(part in ("", ".", "..") for part in scope.removesuffix("/").split("/"))
    ):
        raise ValueError("task scope must be a repository-relative path")


def _contains(scope, grant):
    if grant.endswith("/"):
        return scope == grant[:-1] or scope.startswith(grant)
    return scope == grant


def _scope_list(scopes, description):
    if not isinstance(scopes, list):
        raise ValueError(f"{description} must be a list of repository scopes")
    for scope in scopes:
        validate_scope(scope)
    return scopes


def validate_architecture(modules, ownership):
    """Check dependencies, hierarchical identities, and declared scope grants."""
    validate_dependencies(modules)
    if not isinstance(ownership, dict):
        raise ValueError("ownership must be an object")
    if "task_grants" not in ownership and all("hierarchy" not in module for module in modules.values()):
        return

    grants = ownership.get("task_grants")
    if not isinstance(grants, dict):
        raise ValueError("hierarchical ownership requires task_grants")

    root = None
    lineage = {}
    owners = {}
    for name, module in modules.items():
        hierarchy = module.get("hierarchy")
        if (
            not isinstance(hierarchy, list)
            or len(hierarchy) != 4
            or any(not isinstance(part, str) or not part.strip() or part != part.strip() for part in hierarchy)
            or hierarchy[-1] != name
        ):
            raise ValueError(f"{name}: expected global, sub-global, sub-sub-global, and component IDs")
        if root is None:
            root = hierarchy[0]
        if hierarchy[0] != root:
            raise ValueError(f"{name}: hierarchy must use global ID {root}")
        for index, component_id in enumerate(hierarchy):
            parent = tuple(hierarchy[:index])
            if lineage.setdefault(component_id, parent) != parent:
                raise ValueError(f"{component_id}: conflicting hierarchy parents")

        for scope in _scope_list(module.get("owns"), f"{name}.owns"):
            path = scope.rstrip("/")
            for other_path, other_owner in owners.items():
                overlaps = path == other_path or path.startswith(other_path + "/") or other_path.startswith(path + "/")
                if overlaps and other_owner != name:
                    raise ValueError(f"{scope}: overlapping authority for {name} and {other_owner}")
            owners[path] = name

    for worker, modules_granted in grants.items():
        if not isinstance(worker, str) or not worker.strip() or not isinstance(modules_granted, dict):
            raise ValueError("each worker must have an object of module grants")
        for name, scopes in modules_granted.items():
            if name not in modules:
                raise ValueError(f"{worker}: grant references unknown module {name}")
            for scope in _scope_list(scopes, f"{worker}.{name}"):
                if not any(_contains(scope, owned) for owned in modules[name]["owns"]):
                    raise ValueError(f"{worker}.{name}: grant {scope} is outside module authority")


def validate_task_scope(module, worker, scope, ownership):
    """Check a task against its worker's grants in a validated ownership config."""
    validate_scope(scope)
    if "task_grants" in ownership:
        scopes = ownership["task_grants"].get(worker, {}).get(module, [])
    else:
        # The original flat configuration granted all module assignments by worker prefix.
        scopes = [prefix.rstrip("/") + "/" for prefix in ownership.get("worker_" + worker, [])]
    if not any(_contains(scope, grant) for grant in scopes):
        raise ValueError(f"{module}: scope outside worker ownership")
