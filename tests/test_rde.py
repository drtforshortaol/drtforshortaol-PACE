import json
import unittest
from copy import deepcopy
from pathlib import Path

from pace.rde import current_status, record_review, validate_finding, validate_findings


RESEARCH = Path(__file__).resolve().parents[1] / "research"


class ReviewHistoryTests(unittest.TestCase):
    def setUp(self):
        self.contract = json.loads((RESEARCH / "contract.v0.1.json").read_text(encoding="utf-8"))
        self.finding = json.loads((RESEARCH / "example-finding.json").read_text(encoding="utf-8"))
        self.review = {
            "event_id": "EXAMPLE-REVIEW-001",
            "finding_id": self.finding["finding_id"],
            "kind": "review",
            "reviewer": "Synthetic reviewer",
            "reviewed_at": "2026-11-29T09:15:00-08:00",
            "reason": "Synthetic approval for the fixture",
            "evidence": "internal:synthetic-review",
            "status": "verified",
        }

    def test_corrections_preserve_intake_evidence_and_earlier_reviews(self):
        original = deepcopy(self.finding)
        reviewed = record_review(self.finding, self.review, self.contract)
        correction = {
            **self.review,
            "event_id": "EXAMPLE-CORRECTION-002",
            "kind": "correction",
            "evidence": "internal:synthetic-correction",
            "status": "conflicting",
            "supersedes": self.review["event_id"],
        }
        corrected = record_review(reviewed, correction, self.contract)

        self.assertEqual(self.finding, original)
        self.assertEqual(reviewed["review_history"], [self.review])
        self.assertEqual(corrected["review_history"], [self.review, correction])
        self.assertEqual({key: corrected[key] for key in original}, original)
        self.assertEqual(current_status(reviewed), "verified")
        self.assertEqual(current_status(corrected), "conflicting")
        self.assertTrue(validate_finding(corrected, self.contract))

    def test_superseding_a_status_without_replacing_it_restores_prior_status(self):
        finding = record_review(self.finding, self.review, self.contract)
        correction = {
            **self.review,
            "event_id": "EXAMPLE-CORRECTION-002",
            "kind": "correction",
            "supersedes": self.review["event_id"],
        }
        del correction["status"]

        corrected = record_review(finding, correction, self.contract)
        self.assertEqual(current_status(corrected), self.finding["status"])

    def test_retry_is_idempotent_and_conflicting_event_id_is_rejected(self):
        reviewed = record_review(self.finding, self.review, self.contract)
        retry = record_review(reviewed, self.review, self.contract)
        self.assertEqual(retry, reviewed)
        retry["review_history"][0]["evidence"] = "internal:different"
        self.assertEqual(reviewed["review_history"], [self.review])
        self.assertEqual(len(reviewed["review_history"]), 1)
        with self.assertRaisesRegex(ValueError, "different content"):
            record_review(reviewed, retry["review_history"][0], self.contract)

    def test_import_rejects_duplicate_and_forward_references(self):
        with self.assertRaisesRegex(ValueError, "duplicate review event ID"):
            validate_findings([{**self.finding, "review_history": [self.review, self.review]}], self.contract)
        correction = {
            **self.review,
            "event_id": "EXAMPLE-CORRECTION-002",
            "kind": "correction",
            "supersedes": self.review["event_id"],
        }
        with self.assertRaisesRegex(ValueError, "earlier event on this finding"):
            validate_finding({**self.finding, "review_history": [correction, self.review]}, self.contract)
        with self.assertRaisesRegex(ValueError, "earlier event on this finding"):
            record_review(self.finding, correction, self.contract)

    def test_review_requires_evidence_timestamp_and_matching_finding_id(self):
        for changes, message in (
            ({"reason": ""}, "requires reason"),
            ({"evidence": ""}, "requires evidence"),
            ({"reviewed_at": "2026-11-29T09:15:00"}, "requires a UTC offset"),
            ({"finding_id": "DIFFERENT-FINDING"}, "must match"),
        ):
            with self.subTest(changes=changes):
                with self.assertRaisesRegex(ValueError, message):
                    record_review(self.finding, {**self.review, **changes}, self.contract)
