"""Validate RDE exchange records and retain their original evidence."""

from datetime import datetime


def validate_timestamp(value, name):
    if not isinstance(value, str) or "T" not in value:
        raise ValueError(f"{name} must be an ISO-8601 timestamp")
    try:
        datetime.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"{name} must be an ISO-8601 timestamp") from exc


def validate_finding(finding, contract):
    """Validate RDE exchange metadata without changing source evidence."""
    if not isinstance(finding, dict):
        raise ValueError("finding must be an object")
    missing = [key for key in contract["required"] if key not in finding]
    if missing:
        raise ValueError("missing fields: " + ", ".join(missing))
    if finding["status"] not in contract["statuses"]:
        raise ValueError("invalid research status")
    for key in ("finding_id", "subject_id", "scope", "evidence"):
        if not isinstance(finding[key], str) or not finding[key].strip():
            raise ValueError("invalid field: " + key)
    if not isinstance(finding["source"], dict) or not all(
        isinstance(finding["source"].get(key), str) and finding["source"][key].strip()
        for key in ("uri", "title")
    ):
        raise ValueError("source uri and title required")

    validate_timestamp(finding["collected_at"], "collected_at")
    if "last_reviewed_at" in finding:
        validate_timestamp(finding["last_reviewed_at"], "last_reviewed_at")
    return True


def validate_findings(findings, contract):
    if not isinstance(findings, list):
        raise ValueError("findings must be an array")

    seen = set()
    for index, finding in enumerate(findings, start=1):
        try:
            validate_finding(finding, contract)
        except ValueError as exc:
            raise ValueError(f"finding {index}: {exc}") from exc

        finding_id = finding["finding_id"]
        if finding_id in seen:
            raise ValueError(f"duplicate finding ID: {finding_id}")
        seen.add(finding_id)
