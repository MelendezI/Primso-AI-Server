#!/usr/bin/env python3

import argparse
import hashlib
import json
import os
import tomllib

from pathlib import Path
from datetime import datetime

import psycopg
from dotenv import load_dotenv


CONFIG_PATH = (
    Path(__file__).resolve().parent.parent
    / "config"
    / "trajectory.toml"
)

ENV_FILE = "/opt/prismo-health/config/health-analytics.env"

load_dotenv(ENV_FILE, override=True)

with CONFIG_PATH.open("rb") as file:
    CONFIG = tomllib.load(file)

SOURCE = CONFIG["source"]
SAMPLING = CONFIG["sampling"]
ANALYSIS = CONFIG["analysis"]
METHOD = CONFIG["methodology"]

CONFIG_HASH = hashlib.sha256(
    json.dumps(
        CONFIG,
        sort_keys=True,
        separators=(",", ":")
    ).encode("utf-8")
).hexdigest()


def validate_config():

    minimum = SAMPLING["minimum_valid_interval_seconds"]
    expected = SAMPLING["expected_interval_seconds"]
    maximum = SAMPLING["maximum_valid_interval_seconds"]

    if any(type(v) is not int for v in (
        minimum, expected, maximum
    )):
        raise ValueError("Sampling intervals must be integers.")

    if not 0 < minimum <= expected <= maximum:
        raise ValueError("Invalid sampling interval configuration.")

    short = ANALYSIS["short_window_intervals"]
    long = ANALYSIS["long_window_intervals"]

    if type(short) is not int or type(long) is not int:
        raise ValueError("Window sizes must be integers.")

    if not 2 <= short < long <= 288:
        raise ValueError("Invalid trajectory window sizes.")

    for key in (
        "allow_slopes_across_missing_data",
        "allow_slopes_across_censored_data",
        "estimate_missing_glucose"
    ):
        if CONFIG["integrity"][key] is not False:
            raise ValueError(f"Unsupported setting: {key}")


def connect():

    return psycopg.connect(
        host=os.environ["PGHOST"],
        port=os.environ["PGPORT"],
        dbname=os.environ["PGDATABASE"],
        user=os.environ["PGUSER"],
        password=os.environ["PGPASSWORD"]
    )


def parse_timestamp(value):

    timestamp = datetime.fromisoformat(value)

    if timestamp.utcoffset() is None:
        raise ValueError(
            "Timestamp must contain an explicit timezone offset."
        )

    return timestamp


def build_query():

    short = ANALYSIS["short_window_intervals"]
    long = ANALYSIS["long_window_intervals"]

    return f"""
WITH ordered AS (
    SELECT
        observation_id,
        recorded_at,
        glucose_mg_dl,
        range_status,

        LAG(recorded_at) OVER w AS previous_time,
        LAG(glucose_mg_dl) OVER w AS previous_glucose,
        LAG(range_status) OVER w AS previous_state

    FROM core.glucose_observations

    WHERE source_system = %(source)s
      AND observation_type = %(observation_type)s
      AND quality_status = %(quality_status)s

    WINDOW w AS (
        ORDER BY recorded_at, observation_id
    )
),
rates AS (
    SELECT *,
        CASE
            WHEN glucose_mg_dl IS NOT NULL
             AND previous_glucose IS NOT NULL
             AND range_status IS NULL
             AND previous_state IS NULL
             AND EXTRACT(
                 EPOCH FROM recorded_at - previous_time
             ) BETWEEN %(minimum)s AND %(maximum)s
            THEN
                (glucose_mg_dl - previous_glucose)
                /
                NULLIF(
                    EXTRACT(
                        EPOCH FROM recorded_at - previous_time
                    ) / 60,
                    0
                )
        END AS rate

    FROM ordered
),
rolling AS (
    SELECT *,

        CASE
            WHEN COUNT(rate) OVER short_window = {short}
            THEN AVG(rate) OVER short_window
        END AS short_average,

        CASE
            WHEN COUNT(rate) OVER long_window = {long}
            THEN AVG(rate) OVER long_window
        END AS long_average,

        CASE
            WHEN COUNT(rate) OVER long_window = {long}
            THEN STDDEV_POP(rate) OVER long_window
        END AS rate_variability

    FROM rates

    WINDOW
        short_window AS (
            ORDER BY recorded_at, observation_id
            ROWS BETWEEN {short - 1} PRECEDING
            AND CURRENT ROW
        ),
        long_window AS (
            ORDER BY recorded_at, observation_id
            ROWS BETWEEN {long - 1} PRECEDING
            AND CURRENT ROW
        )
)
SELECT
    observation_id,
    recorded_at,
    glucose_mg_dl,
    range_status,
    ROUND(rate, 3) AS rate,
    ROUND(short_average, 3) AS short_average,
    ROUND(long_average, 3) AS long_average,
    ROUND(rate_variability, 3) AS rate_variability

FROM rolling

WHERE recorded_at BETWEEN %(start)s AND %(end)s

ORDER BY recorded_at, observation_id;
"""


def get_trajectory(start, end):

    validate_config()

    if start >= end:
        raise ValueError("Start must precede end.")

    parameters = {
        "source": SOURCE["system"],
        "observation_type": SOURCE["observation_type"],
        "quality_status": SOURCE["quality_status"],
        "minimum": SAMPLING["minimum_valid_interval_seconds"],
        "maximum": SAMPLING["maximum_valid_interval_seconds"],
        "start": start,
        "end": end
    }

    with connect() as conn:

        conn.read_only = True

        with conn.cursor() as cur:

            cur.execute(build_query(), parameters)

            headers = [column.name for column in cur.description]

            return [
                dict(zip(headers, row))
                for row in cur.fetchall()
            ]


def main():

    parser = argparse.ArgumentParser(
        description="Prismo glucose trajectory analysis"
    )

    parser.add_argument("--start", required=True)
    parser.add_argument("--end", required=True)

    args = parser.parse_args()

    rows = get_trajectory(
        parse_timestamp(args.start),
        parse_timestamp(args.end)
    )

    print("=" * 65)
    print("PRISMO HEALTH - TRAJECTORY ANALYSIS")
    print("=" * 65)

    print(f"Method: {METHOD['id']}")
    print(f"Version: {METHOD['version']}")
    print(f"Configuration SHA256: {CONFIG_HASH}")
    print("Mode: Read-only")
    print("Source timezone: Unverified")
    print("Rate units: mg/dL/min")

    if rows:

        print()
        print(" | ".join(rows[0].keys()))
        print("-" * 100)

        for row in rows:

            print(" | ".join(
                str(value) if value is not None else "N/A"
                for value in row.values()
            ))

    print()
    print("=" * 65)
    print("TRAJECTORY SUMMARY")
    print("=" * 65)

    print(f"Observations analyzed: {len(rows)}")

    print(
        "Numeric observations:",
        sum(r["glucose_mg_dl"] is not None for r in rows)
    )

    print(
        "Censored observations:",
        sum(r["range_status"] in ("HIGH", "LOW") for r in rows)
    )

    print(
        "Valid interval rates:",
        sum(r["rate"] is not None for r in rows)
    )

    print(
        "Valid short-window rates:",
        sum(r["short_average"] is not None for r in rows)
    )

    print(
        "Valid long-window rates:",
        sum(r["long_average"] is not None for r in rows)
    )

    print("Synthetic estimates: None")
    print("Database changes: None")


if __name__ == "__main__":
    main()
