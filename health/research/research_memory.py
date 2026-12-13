"""Private research session persistence."""

import json
import os
import hashlib
import uuid

from datetime import datetime, timezone
from pathlib import Path


ROOT = Path("/srv/ai-data/research/sessions")


def save_session(model, package, interpretation):

    os.umask(0o077)

    ROOT.mkdir(parents=True, exist_ok=True)

    session_id = str(uuid.uuid4())

    created_at = datetime.now(timezone.utc)

    encoded_evidence = json.dumps(
        package,
        sort_keys=True
    ).encode("utf-8")

    evidence_hash = hashlib.sha256(
        encoded_evidence
    ).hexdigest()

    record = {
        "session_id": session_id,
        "created_at": created_at.isoformat(),
        "model": model,
        "workflow": package["workflow"],
        "experiment_id": package["experiment_id"],
        "evidence_sha256": evidence_hash,
        "evidence_package": package,
        "interpretation": interpretation,
        "classification": "ai_generated_interpretation",
        "review_status": "unreviewed",
        "medical_use": False
    }

    destination = ROOT / f"{session_id}.json"

    with destination.open("x", encoding="utf-8") as f:
        json.dump(record, f, indent=2)

    destination.chmod(0o600)

    return destination


def verify_session(record):

    encoded = json.dumps(
        record["evidence_package"],
        sort_keys=True
    ).encode("utf-8")

    calculated = hashlib.sha256(
        encoded
    ).hexdigest()

    return calculated == record["evidence_sha256"]


def list_sessions(experiment_id=None, limit=20):

    if not isinstance(limit, int) or not 1 <= limit <= 100:
        raise ValueError("Invalid session limit.")

    results = []

    for path in ROOT.glob("*.json"):

        record = json.loads(
            path.read_text(encoding="utf-8")
        )

        if experiment_id is not None:
            if record["experiment_id"] != experiment_id:
                continue

        results.append({
            "session_id": record["session_id"],
            "created_at": record["created_at"],
            "model": record["model"],
            "experiment_id": record["experiment_id"],
            "classification": record["classification"],
            "review_status": record["review_status"],
            "evidence_integrity": verify_session(record)
        })

    results.sort(
        key=lambda row: row["created_at"],
        reverse=True
    )

    return results[:limit]


def get_session(session_id):

    identifier = str(uuid.UUID(session_id))

    path = ROOT / f"{identifier}.json"

    record = json.loads(
        path.read_text(encoding="utf-8")
    )

    if not verify_session(record):
        raise ValueError("Evidence integrity check failed.")

    return record
