"""Validate RDE exchange records and retain their original evidence."""

from copy import deepcopy
from datetime import datetime


def validate_timestamp(value, name):
    if not isinstance(value, str) or "T" not in value:
        raise ValueError(f"{name} must be an ISO-8601 timestamp")
    try:
        return datetime.fromisoformat(value)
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
    validate_review_history(finding, contract)
    return True


def validate_review_event(event, finding_id, contract):
    if not isinstance(event, dict):
        raise ValueError("review event must be an object")
    schema = contract.get("review_event")
    if schema is None:
        raise ValueError("contract does not define review events")
    for field in schema["required"]:
        if not isinstance(event.get(field), str) or not event[field].strip():
            raise ValueError(f"review event requires {field}")
    if event["finding_id"] != finding_id:
        raise ValueError("review event finding_id must match the finding")
    if event["kind"] not in schema["kinds"]:
        raise ValueError("invalid review event kind")
    reviewed_at = validate_timestamp(event["reviewed_at"], "reviewed_at")
    if reviewed_at.utcoffset() is None:
        raise ValueError("reviewed_at requires a UTC offset")
    if "status" in event and event["status"] not in contract["statuses"]:
        raise ValueError("invalid review event status")
    if "supersedes" in event and not isinstance(event["supersedes"], str):
        raise ValueError("supersedes must be an earlier event ID")


def validate_review_history(finding, contract):
    events = finding.get("review_history", [])
    if not isinstance(events, list):
        raise ValueError("review_history must be an array")

    seen = set()
    for event in events:
        validate_review_event(event, finding["finding_id"], contract)
        event_id = event["event_id"]
        if event_id in seen:
            raise ValueError(f"duplicate review event ID: {event_id}")
        if "supersedes" in event and event["supersedes"] not in seen:
            raise ValueError("supersedes must refer to an earlier event on this finding")
        seen.add(event_id)


def record_review(finding, event, contract):
    """Append an event and preserve the original finding and prior events."""
    validate_finding(finding, contract)
    validate_review_event(event, finding["finding_id"], contract)
    updated = deepcopy(finding)
    events = updated.setdefault("review_history", [])
    for previous in events:
        if previous["event_id"] == event["event_id"]:
            if previous != event:
                raise ValueError(f"review event ID already has different content: {event['event_id']}")
            return updated

    if "supersedes" in event and all(previous["event_id"] != event["supersedes"] for previous in events):
        raise ValueError("supersedes must refer to an earlier event on this finding")
    events.append(deepcopy(event))
    return updated


def current_status(finding):
    """Read the newest recorded status from active events, or the intake status."""
    events = finding.get("review_history", [])
    superseded = {event["supersedes"] for event in events if "supersedes" in event}
    for event in reversed(events):
        if event["event_id"] not in superseded and "status" in event:
            return event["status"]
    return finding["status"]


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
