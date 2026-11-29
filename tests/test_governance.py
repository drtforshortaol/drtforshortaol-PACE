import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from pace.controller import ROOT, load, validate


class GovernanceTests(unittest.TestCase):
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
