import unittest
from copy import deepcopy
from pace.controller import ROOT, load, validate, cycle, within, transition, validate_finding

class ControllerTests(unittest.TestCase):
    def setUp(self):
        self.config = load(ROOT / "config/project.json")
        self.tasks = [
            {
                "id": task_id, "module": module, "scope": scope, "preferred_worker": worker,
                "worker": worker, "status": "assigned", "priority": 10,
                "acceptance": "Synthetic test fixture", "evidence": None,
            }
            for task_id, module, scope, worker in (
                ("EATERY-R01", "rde", "research/eatery-audit/", "A"),
                ("EATERY-T01", "controller", "app/eatery-tests/", "B"),
            )
        ]

    def test_valid(self):
        self.assertTrue(validate(self.config, self.tasks))

    def test_two_assignments(self):
        self.assertEqual({a["worker"] for a in cycle(self.config, self.tasks)["assignments"]}, {"A", "B"})

    def test_idempotent(self):
        self.assertEqual(len(cycle(self.config, self.tasks)["assignments"]), 2)

    def test_duplicate(self):
        self.tasks.append(deepcopy(self.tasks[0]))
        with self.assertRaises(AssertionError): validate(self.config, self.tasks)

    def test_ownership(self):
        self.tasks[0]["worker"] = "B"
        with self.assertRaises(AssertionError): validate(self.config, self.tasks)

    def test_evidence(self):
        self.tasks[0]["status"] = "completed"
        with self.assertRaises(AssertionError): validate(self.config, self.tasks)

    def test_complete_with_evidence(self):
        result = transition(self.config, self.tasks, "EATERY-R01", "completed", "review:123")
        self.assertEqual(result["status"], "completed")
        self.assertEqual(self.tasks[0]["evidence"], "review:123")

    def test_failed_with_evidence(self):
        result = transition(self.config, self.tasks, "EATERY-T01", "failed", "test log:456")
        self.assertEqual(result["status"], "failed")

    def test_completion_requires_evidence(self):
        with self.assertRaises(ValueError):
            transition(self.config, self.tasks, "EATERY-R01", "completed", "")

    def test_cannot_complete_twice(self):
        transition(self.config, self.tasks, "EATERY-R01", "completed", "review:123")
        with self.assertRaises(ValueError):
            transition(self.config, self.tasks, "EATERY-R01", "completed", "review:124")

    def test_rde_contract_fixture(self):
        contract = load(ROOT / "research/contract.v0.1.json")
        finding = load(ROOT / "research/example-finding.json")
        self.assertTrue(validate_finding(finding, contract))

    def test_rde_rejects_unverified_missing_source(self):
        contract = load(ROOT / "research/contract.v0.1.json")
        finding = load(ROOT / "research/example-finding.json")
        finding["source"] = {}
        with self.assertRaises(ValueError):
            validate_finding(finding, contract)

    def test_rde_rejects_unknown_status(self):
        contract = load(ROOT / "research/contract.v0.1.json")
        finding = load(ROOT / "research/example-finding.json")
        finding["status"] = "made_up"
        with self.assertRaises(ValueError):
            validate_finding(finding, contract)

    def test_path_boundaries(self):
        self.assertFalse(within("researcher/x", "research/"))
        self.assertTrue(within("research/x", "research/"))

    def test_prefix_spoof(self):
        self.tasks[0]["scope"] = "research-malicious/x"
        with self.assertRaises(AssertionError): validate(self.config, self.tasks)

    def test_waiting_task_is_released_after_every_prerequisite_completes(self):
        audit, plan = self.tasks
        followup = dict(audit, id="FOLLOWUP", scope="research/followup/", status="ready", worker=None)
        self.tasks.append(followup)
        plan.update(status="ready", worker=None, depends_on=[followup["id"], audit["id"]])

        self.assertEqual(cycle(self.config, self.tasks)["assignments"], [{"id": audit["id"], "worker": "A"}])
        transition(self.config, self.tasks, audit["id"], "completed", "synthetic audit evidence")
        self.assertEqual(cycle(self.config, self.tasks)["assignments"], [{"id": followup["id"], "worker": "A"}])
        transition(self.config, self.tasks, followup["id"], "completed", "synthetic followup evidence")
        self.assertEqual(cycle(self.config, self.tasks)["assignments"], [{"id": plan["id"], "worker": "B"}])
        self.assertEqual(plan["depends_on"], [followup["id"], audit["id"]])

    def test_waiting_high_priority_task_does_not_block_an_eligible_task(self):
        for status in ("ready", "assigned", "failed"):
            with self.subTest(prerequisite_status=status):
                audit, plan = deepcopy(self.tasks)
                audit.update(status=status, evidence="synthetic failure evidence" if status == "failed" else None)
                plan.update(status="ready", worker=None, depends_on=[audit["id"]])
                fallback = dict(plan, id="FALLBACK", scope="app/fallback/", priority=1, depends_on=[])

                result = cycle(self.config, [audit, plan, fallback])

                self.assertIn({"id": fallback["id"], "worker": "B"}, result["assignments"])
                self.assertEqual(plan["status"], "ready")

    def test_invalid_task_dependency_graphs_are_rejected(self):
        audit, plan = self.tasks
        for dependencies, message in (
            (None, "depends_on must be a list of task IDs"),
            (audit["id"], "depends_on must be a list of task IDs"),
            ([3], "depends_on must be a list of task IDs"),
            ([audit["id"], audit["id"]], "duplicate dependency"),
            (["UNKNOWN"], "unknown dependencies: UNKNOWN"),
            ([plan["id"]], "task dependency cycle"),
        ):
            with self.subTest(dependencies=dependencies):
                plan["depends_on"] = dependencies
                with self.assertRaisesRegex(ValueError, message):
                    validate(self.config, self.tasks)

        audit["depends_on"] = [plan["id"]]
        plan["depends_on"] = [audit["id"]]
        with self.assertRaisesRegex(ValueError, "task dependency cycle"):
            validate(self.config, self.tasks)

    def test_prerequisite_requires_evidence_and_cannot_be_bypassed(self):
        audit, plan = self.tasks
        plan["depends_on"] = [audit["id"]]
        saved = deepcopy(self.tasks)
        with self.assertRaisesRegex(AssertionError, "task prerequisites must be completed"):
            transition(self.config, self.tasks, plan["id"], "completed", "synthetic plan evidence")
        self.assertEqual(self.tasks, saved)

        for status in ("assigned", "completed"):
            with self.subTest(dependent_status=status):
                plan.update(status=status, evidence="synthetic plan evidence")
                with self.assertRaisesRegex(AssertionError, "task prerequisites must be completed"):
                    validate(self.config, self.tasks)

        plan["status"] = "ready"
        audit["status"] = "completed"
        for evidence in (None, "   ", {"unverified": True}):
            with self.subTest(evidence=evidence):
                audit["evidence"] = evidence
                with self.assertRaisesRegex(AssertionError, "completed tasks require evidence"):
                    cycle(self.config, self.tasks)

if __name__ == "__main__":
    unittest.main()
