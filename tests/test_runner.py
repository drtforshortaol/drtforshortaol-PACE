import json
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

from pace import runner


class RunnerTests(unittest.TestCase):
    def setUp(self):
        scratch = TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.state = self.root / "state"
        self.state.mkdir()
        self.output = self.root / "report.json"
        self.git("init", "--quiet")
        self.git(
            "-c", "user.name=PACE Test", "-c", "user.email=pace@example.invalid",
            "commit", "--quiet", "--allow-empty", "-m", "Runner fixture",
        )
        self.snapshot = self.state / "tasks.json"
        self.tasks = [
            {"id": "ASSESS", "status": "assigned", "module": "rde", "scope": "research/assess/", "worker": "A"},
            {
                "id": "PLAN", "status": "ready", "module": "controller",
                "scope": "app/plan/", "preferred_worker": "B", "priority": 1,
            },
            {
                "id": "LEGACY", "status": "completed", "module": "rde",
                "scope": "research/legacy/", "worker": "A", "evidence": "historical acceptance",
            },
            {
                "id": "RECEIPT", "status": "completed", "module": "rde", "scope": "research/receipt/",
                "worker": "A", "evidence": "accepted work", "worker_result": {"task": "RECEIPT"},
            },
        ]
        self.snapshot.write_text(json.dumps(self.tasks, indent=2) + "\n", encoding="utf-8")
        self.original = self.snapshot.read_bytes()

    def git(self, *args):
        return subprocess.run(
            ["git", "-C", str(self.root), *args], check=True, capture_output=True, text=True, timeout=20,
        ).stdout.strip()

    def cli(self, output):
        return subprocess.run(
            [
                sys.executable, "-m", "pace.runner", "--repo", str(self.root),
                "--state-dir", str(self.state), "--output", str(output),
            ],
            cwd=runner.ROOT, capture_output=True, text=True, timeout=20,
        )

    def test_plan_counts_new_assignments_and_verified_receipts_only(self):
        verified = {"task": "RECEIPT", "head": "pinned-head"}
        with patch.object(runner.workers, "verify_accepted_result", return_value=verified) as verify:
            report = runner.plan_run(self.root, self.state)

        verify.assert_called_once_with(self.root, self.tasks[-1])
        self.assertEqual(report["executor"], "deterministic")
        self.assertEqual(report["input_commit"], self.git("rev-parse", "HEAD"))
        self.assertEqual(report["task_snapshot_sha256"], sha256(self.original).hexdigest())
        self.assertEqual(report["plan"]["before"]["assigned"], 1)
        self.assertEqual(report["plan"]["after"]["assigned"], 2)
        self.assertEqual(report["plan"]["assignments"], [{"id": "PLAN", "worker": "B"}])
        self.assertEqual(report["planned_assignment_count"], 1)
        self.assertEqual(report["proposed_tasks"][1]["status"], "assigned")
        self.assertEqual(report["verified_receipts"], [verified])
        self.assertEqual(report["verified_receipt_count"], 1)
        self.assertEqual(self.snapshot.read_bytes(), self.original)

    def test_pass_off_skips_assignments_and_receipt_checks(self):
        (self.state / "pass.json").write_text('{"enabled": false}', encoding="utf-8")
        with (
            patch.object(runner, "cycle") as cycle,
            patch.object(runner.workers, "verify_accepted_result") as verify,
        ):
            report = runner.plan_run(self.root, self.state)

        cycle.assert_not_called()
        verify.assert_not_called()
        self.assertFalse(report["pass_enabled"])
        self.assertIsNone(report["plan"])
        self.assertIsNone(report["proposed_tasks"])
        self.assertEqual(report["planned_assignment_count"], 0)
        self.assertEqual(report["verified_receipt_count"], 0)

    def test_cli_writes_report_and_cannot_overwrite_queue(self):
        (self.state / "pass.json").write_text('{"enabled": false}', encoding="utf-8")
        generated = self.cli(self.output)
        self.assertEqual(generated.returncode, 0, generated.stderr)
        self.assertFalse(json.loads(self.output.read_text(encoding="utf-8"))["pass_enabled"])
        self.assertEqual(json.loads(generated.stdout), {
            "input_commit": self.git("rev-parse", "HEAD"),
            "pass_enabled": False,
            "planned_assignment_count": 0,
            "verified_receipt_count": 0,
        })

        denied = self.cli(self.snapshot)
        self.assertEqual(denied.returncode, 2)
        self.assertIn("report output must be outside PACE state", denied.stderr)
        self.assertEqual(self.snapshot.read_bytes(), self.original)
