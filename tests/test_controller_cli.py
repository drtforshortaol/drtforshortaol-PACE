import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from pace.controller import ROOT, load, task_lock, write_json


class ControllerCLITests(unittest.TestCase):
    def setUp(self):
        sandbox = tempfile.TemporaryDirectory()
        self.addCleanup(sandbox.cleanup)
        self.state_dir = Path(sandbox.name)
        self.task_path = self.state_dir / "tasks.json"
        self.report_path = self.state_dir / "reports.json"
        tasks = [
            {
                "id": f"DEMO-{worker}",
                "module": module,
                "scope": scope,
                "preferred_worker": worker,
                "worker": None,
                "status": "ready",
                "priority": 10,
                "acceptance": "Synthetic lifecycle demonstration",
                "evidence": None,
            }
            for worker, module, scope in (
                ("A", "rde", "research/demo/"), ("B", "controller", "app/demo/"),
            )
        ]
        self.task_path.write_text(json.dumps(tasks), encoding="utf-8")

    def command(self, *args):
        return [sys.executable, "-m", "pace.controller", "--state-dir", str(self.state_dir), *args]

    def run_cli(self, *args, check=True):
        return subprocess.run(self.command(*args), cwd=ROOT, capture_output=True, text=True, check=check, timeout=20)

    def test_synthetic_lifecycle_persists_across_commands(self):
        report = json.loads(self.run_cli("cycle").stdout)
        self.assertEqual(report["before"]["ready"], 2)
        self.assertEqual(report["after"]["assigned"], 2)
        self.assertEqual(load(self.report_path), report)

        original = self.task_path.read_bytes()
        rejected = self.run_cli("complete", "--task", "DEMO-A", check=False)
        self.assertEqual(rejected.returncode, 2)
        self.assertEqual(self.task_path.read_bytes(), original)

        self.run_cli("complete", "--task", "DEMO-A", "--evidence", "synthetic:review")
        self.run_cli("fail", "--task", "DEMO-B", "--evidence", "synthetic:test failure")

        summary = json.loads(self.run_cli("summary").stdout)
        self.assertEqual(summary, {"counts": {"ready": 0, "assigned": 0, "completed": 1, "failed": 1}, "assignments": []})
        status = json.loads(self.run_cli("status").stdout)
        self.assertEqual([task["evidence"] for task in status["tasks"]], ["synthetic:review", "synthetic:test failure"])
        self.assertEqual(load(self.report_path), report)

    def test_simultaneous_transitions_keep_both_updates(self):
        self.run_cli("cycle")
        processes = []
        try:
            with task_lock(self.task_path):
                for worker in ("A", "B"):
                    command = self.command("complete", "--task", f"DEMO-{worker}", "--evidence", "synthetic:review")
                    processes.append(subprocess.Popen(command, cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE))
                for process in processes:
                    with self.assertRaises(subprocess.TimeoutExpired):
                        process.wait(timeout=0.25)
            for process in processes:
                _, stderr = process.communicate(timeout=20)
                self.assertEqual(process.returncode, 0, stderr.decode())
            self.assertEqual([task["status"] for task in load(self.task_path)], ["completed", "completed"])
        finally:
            for process in processes:
                if process.poll() is None:
                    process.kill()
                process.communicate()

    def test_failed_atomic_replace_preserves_snapshot(self):
        snapshot = self.task_path.read_bytes()
        with patch.object(Path, "replace", side_effect=OSError("interrupted replacement")):
            with self.assertRaises(OSError):
                write_json(self.task_path, [])
        self.assertEqual(self.task_path.read_bytes(), snapshot)
        self.assertEqual(list(self.state_dir.glob(".pace-*.tmp")), [])

    def test_task_state_remains_available_when_cycle_report_cannot_be_saved(self):
        self.report_path.mkdir()
        cycle_result = self.run_cli("cycle")
        self.assertIn("Could not update the cycle report", cycle_result.stderr)
        summary = json.loads(self.run_cli("summary").stdout)
        self.assertEqual(summary["counts"]["assigned"], 2)

    def test_pass_pause_persists_and_resume_assigns_tasks(self):
        original = self.task_path.read_bytes()
        self.assertTrue(json.loads(self.run_cli("pass-status").stdout)["enabled"])
        self.run_cli("pass-off")
        self.assertFalse(json.loads(self.run_cli("pass-status").stdout)["enabled"])
        paused = json.loads(self.run_cli("cycle").stdout)
        self.assertEqual(paused["before"], paused["after"])
        self.assertEqual(self.task_path.read_bytes(), original)
        self.assertFalse(self.report_path.exists())

        self.run_cli("pass-on")
        resumed = json.loads(self.run_cli("cycle").stdout)
        self.assertEqual(resumed["after"]["assigned"], 2)

    def test_cycle_leaves_task_with_unresolved_authorization_ready(self):
        tasks = load(self.task_path)
        tasks[0]["blocked_on"] = "authorization"
        write_json(self.task_path, tasks)

        result = json.loads(self.run_cli("cycle").stdout)
        self.assertEqual(result["assignments"], [{"id": "DEMO-B", "worker": "B"}])
        self.assertEqual(load(self.task_path)[0]["status"], "ready")
        status = json.loads(self.run_cli("pass-status").stdout)
        self.assertEqual(status["interruptions"], [{"id": "DEMO-A", "reason": "authorization"}])

    def test_malformed_pass_state_stops_assignment_and_validation(self):
        original = self.task_path.read_bytes()
        (self.state_dir / "pass.json").write_text('{"enabled": "false"}', encoding="utf-8")
        for action in ("cycle", "validate"):
            with self.subTest(action=action):
                result = self.run_cli(action, check=False)
                self.assertEqual(result.returncode, 2)
                self.assertIn("boolean enabled value", result.stderr)
        self.assertEqual(self.task_path.read_bytes(), original)

    def test_optimized_python_enforces_assignment_ownership(self):
        tasks = load(self.task_path)
        tasks[0]["scope"] = "app/demo/"
        write_json(self.task_path, tasks)
        original = self.task_path.read_bytes()
        command = self.command("cycle")
        command.insert(1, "-O")

        result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=20)
        self.assertEqual(result.returncode, 2)
        self.assertIn("scope outside worker ownership", result.stderr)
        self.assertEqual(self.task_path.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
