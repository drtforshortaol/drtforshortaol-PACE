import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from pace.controller import ROOT, load, validate


class GovernanceTests(unittest.TestCase):
    def test_controller_checks_scope_against_the_assigned_module(self):
        config = load(ROOT / "config/project.json")
        tasks = load(ROOT / "state/tasks.json")
        tasks[0]["module"] = "controller"
        with self.assertRaisesRegex(AssertionError, "outside worker ownership"):
            validate(config, tasks)

    def test_controller_rejects_unknown_and_circular_dependencies(self):
        for dependencies, message in ((["missing"], "unknown dependencies"), (["age"], "dependency cycle")):
            with self.subTest(dependencies=dependencies):
                config = load(ROOT / "config/project.json")
                config["modules"]["age"]["depends_on"] = dependencies
                with self.assertRaisesRegex(ValueError, message):
                    validate(config, load(ROOT / "state/tasks.json"))

    def test_cli_checks_exchange_bundle_timestamps_and_finding_identity(self):
        finding = load(ROOT / "research/example-finding.json")
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "findings.json"
            command = [sys.executable, "-m", "pace.controller", "validate", "--findings", str(path)]
            for findings, message in (
                ([finding], None),
                ([finding, finding], "duplicate finding ID"),
                ([{**finding, "collected_at": "yesterday"}], "collected_at must be an ISO-8601 timestamp"),
            ):
                with self.subTest(message=message):
                    path.write_text(json.dumps(findings), encoding="utf-8")
                    result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=20)
                    if message is None:
                        self.assertEqual(result.returncode, 0, result.stderr)
                        self.assertTrue(json.loads(result.stdout)["valid"])
                    else:
                        self.assertEqual(result.returncode, 2)
                        self.assertIn(message, result.stderr)

    def test_cli_reviews_preserve_source_and_support_safe_retries(self):
        finding = load(ROOT / "research/example-finding.json")
        original = [finding, {**finding, "finding_id": "EXAMPLE-002"}]
        with tempfile.TemporaryDirectory() as directory:
            findings_path = Path(directory) / "findings.json"
            event_path = Path(directory) / "event.json"
            findings_path.write_text(json.dumps(original), encoding="utf-8")
            command = [
                sys.executable, "-m", "pace.controller", "record-review",
                "--findings", str(findings_path), "--review-event", str(event_path),
            ]
            review = {
                "event_id": "REVIEW-001",
                "finding_id": finding["finding_id"],
                "kind": "review",
                "reviewer": "synthetic-reviewer",
                "reviewed_at": "2026-11-29T18:34:00Z",
                "reason": "Synthetic review",
                "evidence": "synthetic:review",
                "status": "provisional",
            }
            correction = {
                **review,
                "event_id": "REVIEW-002",
                "kind": "correction",
                "reviewed_at": "2026-11-29T18:35:00Z",
                "reason": "Synthetic correction",
                "evidence": "synthetic:correction",
                "status": "unverified",
                "supersedes": "REVIEW-001",
            }

            for event, appended in ((review, True), (correction, True), (correction, False)):
                event_path.write_text(json.dumps(event), encoding="utf-8")
                result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=20)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(json.loads(result.stdout), {
                    "finding_id": finding["finding_id"],
                    "event_id": event["event_id"],
                    "current_status": event["status"],
                    "appended": appended,
                })

            updated, untouched = load(findings_path)
            self.assertEqual(untouched, original[1])
            self.assertEqual({key: updated[key] for key in finding}, finding)
            self.assertEqual(updated["review_history"], [review, correction])

            unchanged = findings_path.read_bytes()
            event_path.write_text(json.dumps({**correction, "evidence": "synthetic:modified"}), encoding="utf-8")
            result = subprocess.run(command, cwd=ROOT, capture_output=True, text=True, timeout=20)
            self.assertEqual(result.returncode, 2)
            self.assertEqual(findings_path.read_bytes(), unchanged)
