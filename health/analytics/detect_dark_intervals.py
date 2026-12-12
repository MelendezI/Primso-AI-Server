#!/usr/bin/env python3

import os
import argparse
import hashlib
import json
from psycopg.types.json import Jsonb
import tomllib
from pathlib import Path
from datetime import timedelta

import psycopg
from dotenv import load_dotenv


CONFIG_PATH = (
    Path(__file__).resolve().parent.parent
    / "config"
    / "dark_data.toml"
)

ENV_FILE = "/opt/prismo-health/config/health-analytics.env"

load_dotenv(ENV_FILE, override=True)

with CONFIG_PATH.open("rb") as file:
    CONFIG = tomllib.load(file)

SOURCE = CONFIG["source"]
DETECTION = CONFIG["detection"]
METHOD = CONFIG["methodology"]

CONFIG_HASH = hashlib.sha256(
    json.dumps(
        CONFIG,
        sort_keys=True,
        separators=(",", ":")
    ).encode("utf-8")
).hexdigest()


def validate_config():

    expected = DETECTION["expected_interval_seconds"]
    threshold = DETECTION["minimum_gap_seconds"]

    if type(expected) is not int or expected <= 0:
        raise ValueError("Invalid expected observation interval.")

    if type(threshold) is not int or threshold <= expected:
        raise ValueError("Invalid gap detection threshold.")

    if CONFIG["boundaries"]["include_unbounded_intervals"] is not False:
        raise ValueError("Unbounded detection is not supported.")

    if CONFIG["boundaries"]["source_timezone_verified"] is not False:
        raise ValueError("Source timezone remains unverified.")

    if CONFIG["evidence"]["infer_gap_reason"] is not False:
        raise ValueError("Automatic cause inference is not supported.")

    if CONFIG["evidence"]["estimate_glucose"] is not False:
        raise ValueError("Glucose reconstruction is not supported.")


def connect():

    return psycopg.connect(
        host=os.environ["PGHOST"],
        port=os.environ["PGPORT"],
        dbname=os.environ["PGDATABASE"],
        user=os.environ["PGUSER"],
        password=os.environ["PGPASSWORD"]
    )


DETECTION_QUERY = """
WITH ordered AS (
    SELECT
        observation_id,
        recorded_at,

        LAG(observation_id) OVER (
            ORDER BY recorded_at, observation_id
        ) AS preceding_id,

        LAG(recorded_at) OVER (
            ORDER BY recorded_at, observation_id
        ) AS preceding_timestamp

    FROM core.glucose_observations

    WHERE observation_type = %(observation_type)s
      AND source_system = %(source_system)s
      AND quality_status = %(quality_status)s
),
intervals AS (
    SELECT
        preceding_id,
        observation_id AS following_id,
        preceding_timestamp,
        recorded_at AS following_timestamp,

        EXTRACT(
            EPOCH FROM recorded_at - preceding_timestamp
        ) AS spacing_seconds

    FROM ordered

    WHERE preceding_timestamp IS NOT NULL
)
SELECT
    preceding_id,
    following_id,
    preceding_timestamp,
    following_timestamp,
    spacing_seconds

FROM intervals

WHERE spacing_seconds >= %(threshold)s

ORDER BY preceding_timestamp;
"""


SAVE_QUERY = """
INSERT INTO analytics.dark_intervals (
    started_at,
    ended_at,
    gap_reason,
    preceding_observation_id,
    following_observation_id,
    detection_method,
    detector_version,
    config_sha256,
    detection_config,
    source_timezone_verified,
    validation_status,
    status
)
VALUES (
    %s, %s, %s, %s, %s, %s,
    %s, %s, %s, %s, %s, %s
)
ON CONFLICT ON CONSTRAINT
    dark_interval_detection_unique
DO NOTHING;
"""


def save_intervals(cur, rows):

    inserted = 0

    for row in rows:

        previous_id, next_id, previous, following, seconds = row

        cur.execute(SAVE_QUERY, (
            previous,
            following,
            None,
            previous_id,
            next_id,
            METHOD["id"],
            METHOD["version"],
            CONFIG_HASH,
            Jsonb(CONFIG),
            False,
            "experimental",
            "detected"
        ))

        inserted += cur.rowcount

    return inserted


def main():

    parser = argparse.ArgumentParser(
        description="Prismo Dark Data Detection"
    )

    parser.add_argument(
        "--save",
        action="store_true",
        help="Save experimental detected intervals"
    )

    args = parser.parse_args()

    validate_config()

    print("=" * 65)
    print("PRISMO HEALTH - DARK DATA DETECTION")
    print("=" * 65)

    print(
        "Mode: Save experimental intervals"
        if args.save else
        "Mode: Read-only preview"
    )

    print(f"Configuration SHA256: {CONFIG_HASH}")
    print(f"Method: {METHOD['id']}")
    print(f"Version: {METHOD['version']}")
    print(f"Source: {SOURCE['system']}")
    print("Source timezone: Unverified")

    print(
        f"Expected spacing: "
        f"{DETECTION['expected_interval_seconds']} seconds"
    )

    print(
        f"Detection threshold: "
        f"{DETECTION['minimum_gap_seconds']} seconds"
    )

    with connect() as conn:

        conn.read_only = not args.save

        with conn.cursor() as cur:

            cur.execute(DETECTION_QUERY, {
                "observation_type": SOURCE["observation_type"],
                "source_system": SOURCE["system"],
                "quality_status": SOURCE["quality_status"],
                "threshold": DETECTION["minimum_gap_seconds"]
            })

            rows = cur.fetchall()

            inserted = 0

            if args.save:
                inserted = save_intervals(cur, rows)

    total_spacing = 0

    for number, row in enumerate(rows, start=1):

        previous_id, next_id, previous, following, seconds = row

        duration = timedelta(seconds=float(seconds))

        total_spacing += seconds

        print()
        print(f"Interval {number}")
        print(f"  Preceding observation: {previous_id}")
        print(f"  Following observation: {next_id}")
        print(f"  Previous timestamp: {previous}")
        print(f"  Following timestamp: {following}")
        print(f"  Observation spacing: {duration}")
        print("  Cause: Unknown")
        print("  Supporting evidence: Not evaluated")

    print()
    print("=" * 65)
    print("DETECTION SUMMARY")
    print("=" * 65)

    print(f"Detected intervals: {len(rows)}")

    if rows:

        longest = max(row[4] for row in rows)

        print(
            f"Longest observation spacing: "
            f"{timedelta(seconds=float(longest))}"
        )

    print(
        f"Combined flagged spacing: "
        f"{timedelta(seconds=float(total_spacing))}"
    )

    print("Glucose reconstruction: None")
    if args.save:
        print(f"New intervals inserted: {inserted}")
        print(f"Existing matching intervals: {len(rows) - inserted}")
    else:
        print("Database changes: None")


if __name__ == "__main__":
    main()
