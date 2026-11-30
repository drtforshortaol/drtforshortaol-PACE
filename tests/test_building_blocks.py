import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from pace.building_blocks import REGISTRY, discover, validate_registry
from pace.storage import load


def component(component_id, *, version="1.0", status="candidate", targets=("consumer-v1",), dependencies=()):
    return {
        "id": component_id,
        "version": version,
        "source": "synthetic:source",
        "validation": "synthetic:test-run",
        "status": status,
        "approval": "synthetic:approval",
        "compatible_with": list(targets),
        "dependencies": [{"id": item, "version": release} for item, release in dependencies],
    }


def catalog(components, *, authority="approved"):
    return {"schema_version": "1.0", "authority": authority, "approval": "synthetic:approval", "components": components}


class BuildingBlocksTests(unittest.TestCase):
    def test_discovery_checks_exact_dependency_versions_compatibility_and_approval(self):
        components = [
            component("base", status="approved"),
            component("base", version="2.0", status="approved", targets=("consumer-v2",)),
            component("candidate"),
            component("ready", status="approved", dependencies=(("base", "1.0"),)),
            component("blocked", status="approved", dependencies=(("candidate", "1.0"),)),
            component("incompatible", status="approved", dependencies=(("base", "2.0"),)),
        ]
        result = discover(catalog(components), "consumer-v1")
        self.assertEqual({item["id"]: item["reusable"] for item in result["matches"]}, {
            "base": True, "candidate": False, "ready": True, "blocked": False,
        })
        provisional = discover(catalog(components, authority="provisional"), "consumer-v1")
        self.assertFalse(any(item["reusable"] for item in provisional["matches"]))

    def test_registry_rejects_missing_and_circular_dependencies(self):
        first = component("first", dependencies=(("second", "1.0"),))
        second = component("second", dependencies=(("first", "1.0"),))
        with self.assertRaisesRegex(ValueError, "missing dependency"):
            validate_registry(catalog([first]))
        with self.assertRaisesRegex(ValueError, "circular"):
            validate_registry(catalog([first, second]))

    def test_registration_is_durable_idempotent_and_candidate_only(self):
        with tempfile.TemporaryDirectory() as directory:
            registry_path = Path(directory) / "registry.json"
            record_path = Path(directory) / "candidate.json"
            registry_path.write_text(json.dumps(catalog([], authority="provisional")), encoding="utf-8")
            command = [
                sys.executable, "-m", "pace.building_blocks", "--registry", str(registry_path),
                "register", "--component", str(record_path),
            ]
            record = component("example")
            record_path.write_text(json.dumps(record), encoding="utf-8")
            first = subprocess.run(command, capture_output=True, text=True, check=True, timeout=20)
            self.assertTrue(json.loads(first.stdout)["registered"])
            snapshot = registry_path.read_bytes()
            retry = subprocess.run(command, capture_output=True, text=True, check=True, timeout=20)
            self.assertFalse(json.loads(retry.stdout)["registered"])
            self.assertEqual(load(registry_path)["components"], [record])

            for replacement in ({**record, "source": "synthetic:other"}, component("other", status="approved")):
                record_path.write_text(json.dumps(replacement), encoding="utf-8")
                result = subprocess.run(command, capture_output=True, text=True, timeout=20)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(registry_path.read_bytes(), snapshot)

    def test_repository_registry_is_valid(self):
        validate_registry(load(REGISTRY))
