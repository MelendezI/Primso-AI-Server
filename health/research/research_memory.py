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
