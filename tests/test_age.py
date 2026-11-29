import unittest

from pace.age import validate_architecture, validate_task_scope
from pace.controller import ROOT, load


class AgeOwnershipTests(unittest.TestCase):
    def setUp(self):
        self.modules = load(ROOT / "config/project.json")["modules"]
        self.ownership = load(ROOT / "config/ownership.json")

    def test_migrated_architecture_keeps_pilot_scopes(self):
        validate_architecture(self.modules, self.ownership)
        for task in load(ROOT / "state/tasks.json"):
            validate_task_scope(task["module"], task["worker"], task["scope"], self.ownership)

    def test_grants_require_worker_module_and_path_match(self):
        for module, worker, scope in (
            ("controller", "A", "research/demo/"),
            ("rde", "B", "research/demo/"),
            ("rde", "A", "research-extra/demo/"),
        ):
            with self.subTest(module=module, worker=worker, scope=scope):
                with self.assertRaisesRegex(ValueError, "scope outside worker ownership"):
                    validate_task_scope(module, worker, scope, self.ownership)

    def test_file_scope_grants_only_the_exact_path(self):
        self.ownership["task_grants"]["A"]["age"] = ["config/ownership.json"]
        validate_architecture(self.modules, self.ownership)
        validate_task_scope("age", "A", "config/ownership.json", self.ownership)
        with self.assertRaisesRegex(ValueError, "scope outside worker ownership"):
            validate_task_scope("age", "A", "config/ownership.json/example", self.ownership)

    def test_task_scope_rejects_ambiguous_separators(self):
        with self.assertRaisesRegex(ValueError, "repository-relative path"):
            validate_task_scope("rde", "A", "research/demo/../private/", self.ownership)

    def test_sibling_grant_cannot_modify_another_authority(self):
        self.ownership["task_grants"]["A"]["rde"].append("state/")
        with self.assertRaisesRegex(ValueError, "outside module authority"):
            validate_architecture(self.modules, self.ownership)

    def test_scope_owned_by_two_modules_is_rejected(self):
        self.modules["controller"]["owns"].append("research/audit/")
        with self.assertRaisesRegex(ValueError, "overlapping authority"):
            validate_architecture(self.modules, self.ownership)

    def test_invalid_hierarchies_are_rejected(self):
        original = self.modules["rde"]["hierarchy"]
        for hierarchy, message in (
            (original[1:], "expected global"),
            (["different-project", *original[1:]], "hierarchy must use global ID"),
            (["pace", "research", "task-lifecycle", "rde"], "conflicting hierarchy parents"),
        ):
            with self.subTest(hierarchy=hierarchy):
                self.modules["rde"]["hierarchy"] = hierarchy
                with self.assertRaisesRegex(ValueError, message):
                    validate_architecture(self.modules, self.ownership)

    def test_legacy_config_can_still_validate_existing_scopes(self):
        for module in self.modules.values():
            module.pop("hierarchy")
        legacy = {"worker_A": ["research/"], "worker_B": ["app/"]}
        validate_architecture(self.modules, legacy)
        validate_task_scope("rde", "A", "research/eatery-audit/", legacy)
        validate_task_scope("controller", "B", "app/eatery-tests/", legacy)

    def test_hierarchy_does_not_fall_back_to_legacy_grants(self):
        with self.assertRaisesRegex(ValueError, "hierarchical ownership requires task_grants"):
            validate_architecture(self.modules, {"worker_A": ["research/"]})
