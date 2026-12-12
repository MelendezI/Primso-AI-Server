#!/usr/bin/env python3

import json
import os
from pathlib import Path

from run_adaptive_experiment import (
    get_observations,
    get_cases,
    CEILING,
    CONFIG
)

OUTPUT = Path(
    "/srv/ai-data/research/dark-data/"
    "workbench_data.json"
)


def encode_rows(rows, origin):

    return [
        {
            "timestamp": row[0].isoformat(),
            "minutes": (
                row[0] - origin
            ).total_seconds() / 60,
            "glucose": row[1]
        }
        for row in rows
    ]


def main():

    os.umask(0o077)

    cases = get_cases(get_observations())

    result = {
        "experiment": "DD-VIZ-002",
        "ceiling": CEILING,
        "status": "experimental",
        "source_timezone_verified": False,
        "medical_use": False,
        "models": CONFIG["models"],
        "cases": []
    }

    for number, (before, hidden, after) in enumerate(
        cases, start=1
    ):

        origin = before[0][0]

        result["cases"].append({
            "case_number": number,
            "case_key": hidden[0][0].isoformat(),
            "before": encode_rows(before, origin),
            "reference_hidden": encode_rows(hidden, origin),
            "after": encode_rows(after, origin),
            "hidden_count": len(hidden)
        })

    OUTPUT.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    OUTPUT.write_text(
        json.dumps(result, indent=2),
        encoding="utf-8"
    )

    OUTPUT.chmod(0o600)

    print("=" * 65)
    print("PRISMO - RESEARCH WORKBENCH EXPORT")
    print("=" * 65)
    print(f"Research cases: {len(cases)}")
    print(f"Output: {OUTPUT}")
    print("Database changes: None")
    print("Medical use: Prohibited")


if __name__ == "__main__":
    main()
