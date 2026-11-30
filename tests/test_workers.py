import json
import subprocess
import sys
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

from pace.controller import ROOT, load, transition
from pace.workers import accept_result, issue_contract, verify_accepted_result, verify_branch


class WorkerContractTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.repo = Path(directory.name)
        self.git("init", "-b", "development")
        self.git("config", "user.name", "PACE Test")
        self.git("config", "user.email", "pace-test@example.invalid")
        self.commit("README.md", "baseline")
        self.base = self.git("rev-parse", "HEAD")
        self.task = {
            "id": "DEMO-A", "worker": "A", "module": "rde", "scope": "research/demo/",
            "status": "assigned", "acceptance": "Synthetic report", "evidence": None,
        }

    def git(self, *args):
        result = subprocess.run(
            ["git", "-C", str(self.repo), *args], check=True, capture_output=True, text=True, timeout=20,
        )
        return result.stdout.strip()

    def commit(self, name, content):
        path = self.repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        self.git("add", name)
        self.git("commit", "-m", name)
        return self.git("rev-parse", "HEAD")

    def worker_branch(self):
        contract = issue_contract(self.repo, self.task, self.base, ["review"])
        self.git("switch", "-c", contract["branch"])
        return self.commit("research/demo/report.md", "sample evidence")

    def test_acceptance_requires_integration_and_check_evidence(self):
        head = self.worker_branch()
        self.assertEqual(verify_branch(self.repo, self.task)["paths"], ["research/demo/report.md"])
        self.git("switch", "development")
        with self.assertRaisesRegex(ValueError, "must be integrated"):
            accept_result(self.repo, self.task, self.base, ["review=sample"])
        self.assertEqual(self.task["status"], "assigned")

        self.git("merge", "--no-ff", "-m", "Integrate worker", "workers/DEMO-A")
        integration = self.git("rev-parse", "HEAD")
        with self.assertRaisesRegex(ValueError, "every required check"):
            accept_result(self.repo, self.task, integration, [])
        result = accept_result(self.repo, self.task, integration, ["review=sample"])
        self.assertEqual(result["head"], head)
        self.assertEqual(self.task["status"], "completed")
        self.assertEqual(accept_result(self.repo, self.task, integration, ["review=sample"]), result)

    def test_verification_rejects_reverted_changes_outside_scope(self):
        self.worker_branch()
        self.commit("README.md", "outside scope")
        self.commit("README.md", "baseline")
        with self.assertRaisesRegex(ValueError, "outside its scope"):
            verify_branch(self.repo, self.task)

    def test_acceptance_rejects_changes_to_worker_content_during_integration(self):
        self.worker_branch()
        self.git("switch", "development")
        self.git("merge", "--no-ff", "-m", "Integrate worker", "workers/DEMO-A")
        changed = self.commit("research/demo/report.md", "changed after review")
        with self.assertRaisesRegex(ValueError, "changed the reviewed worker scope"):
            accept_result(self.repo, self.task, changed, ["review=sample"])

    def test_accepted_result_is_verified_in_a_detached_checkout_without_worker_ref(self):
        self.worker_branch()
        self.git("switch", "development")
        self.git("merge", "--no-ff", "-m", "Integrate worker", "workers/DEMO-A")
        integration = self.git("rev-parse", "HEAD")
        result = accept_result(self.repo, self.task, integration, ["review=sample"])
        snapshot = deepcopy(self.task)
        later = self.commit("research/demo/report.md", "legitimate later change")
        self.git("switch", "--detach", later)
        self.git("branch", "-d", "workers/DEMO-A")

        self.assertEqual(verify_accepted_result(self.repo, self.task), result)
        self.assertEqual(self.task, snapshot)
        self.assertEqual(self.git("status", "--porcelain"), "")

        altered = deepcopy(self.task)
        altered["worker_result"]["integration"] = later
        altered["evidence"] = f"Git integration {later}"
        with self.assertRaisesRegex(ValueError, "changed the reviewed worker scope"):
            verify_accepted_result(self.repo, altered)

    def test_accepted_result_rejects_inconsistent_paths_and_check_references(self):
        self.worker_branch()
        self.git("switch", "development")
        self.git("merge", "--no-ff", "-m", "Integrate worker", "workers/DEMO-A")
        integration = self.git("rev-parse", "HEAD")
        accept_result(self.repo, self.task, integration, ["review=sample"])

        for field, value, message in (
            ("paths", ["research/demo/missing.md"], "does not match the worker history"),
            ("checks", {"review": " "}, "evidence for every required check"),
            ("checks", {"other": "sample"}, "evidence for every required check"),
        ):
            with self.subTest(field=field, value=value):
                altered = deepcopy(self.task)
                altered["worker_result"][field] = value
                with self.assertRaisesRegex(ValueError, message):
                    verify_accepted_result(self.repo, altered)

    def test_legacy_completion_cannot_bypass_contract(self):
        self.worker_branch()
        with self.assertRaisesRegex(ValueError, "require acceptance"):
            transition(load(ROOT / "config/project.json"), [self.task], "DEMO-A", "completed", "manual")

    def test_cli_acceptance_advances_one_cycle_under_pass_and_is_safe_to_replay(self):
        head = self.worker_branch()
        self.git("switch", "development")
        self.git("merge", "--no-ff", "-m", "Integrate worker", "workers/DEMO-A")
        integration = self.git("rev-parse", "HEAD")
        state = self.repo / "state"
        state.mkdir()
        snapshot = state / "tasks.json"
        pass_path = state / "pass.json"
        dependent = {
            "id": "DEMO-B", "worker": None, "preferred_worker": "B", "module": "controller",
            "scope": "app/demo/", "status": "ready", "priority": 1, "depends_on": [self.task["id"]],
        }
        command = [
            sys.executable, "-m", "pace.workers", "--repo", str(self.repo), "--state-dir", str(state),
            "accept", "--task", self.task["id"], "--integration", integration,
        ]
        checked = ["--checked", "review=synthetic review"]
        initial = json.dumps([self.task, dependent]).encode("utf-8")
        snapshot.write_bytes(initial)
        rejected = subprocess.run(
            [*command, "--advance"], cwd=ROOT, capture_output=True, text=True, timeout=20,
        )
        self.assertEqual(rejected.returncode, 2, rejected.stderr)
        self.assertIn("provide evidence for every required check", rejected.stderr)
        self.assertEqual(snapshot.read_bytes(), initial)

        for enabled, advance in ((True, True), (False, True), (True, False)):
            with self.subTest(enabled=enabled, advance=advance):
                snapshot.write_bytes(initial)
                pass_path.write_text(json.dumps({"enabled": enabled}), encoding="utf-8")
                options = ["--advance"] if advance else []
                accepted = subprocess.run(
                    [*command, *checked, *options], cwd=ROOT, capture_output=True, text=True, timeout=20,
                )
                self.assertEqual(accepted.returncode, 0, accepted.stderr)
                result = json.loads(accepted.stdout)
                receipt = result["receipt"] if advance else result
                self.assertEqual(receipt["head"], head)
                completed, followup = load(snapshot)
                self.assertEqual(completed["worker_result"], receipt)
                self.assertEqual(completed["status"], "completed")
                self.assertEqual(followup["status"], "assigned" if enabled and advance else "ready")
                if advance:
                    assignments = [{"id": dependent["id"], "worker": "B"}] if enabled else []
                    self.assertEqual(result["cycle"]["assignments"], assignments)

                saved = snapshot.read_bytes()
                pass_path.write_text('{"enabled": true}', encoding="utf-8")
                replay = subprocess.run(
                    [*command, *checked, "--advance"], cwd=ROOT, capture_output=True, text=True, timeout=20,
                )
                self.assertEqual(replay.returncode, 0, replay.stderr)
                self.assertEqual(json.loads(replay.stdout), {"receipt": receipt, "cycle": None})
                self.assertEqual(snapshot.read_bytes(), saved)
