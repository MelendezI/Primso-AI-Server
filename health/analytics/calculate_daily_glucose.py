#!/usr/bin/env python3

import argparse
import hashlib
import json
from datetime import datetime, timedelta, timezone
from psycopg.types.json import Jsonb
import os
from zoneinfo import ZoneInfo

import psycopg
from dotenv import load_dotenv
from analytics_config import load_config

CONFIG = load_config()
RANGES = CONFIG["glucose_ranges"]

CONFIG_HASH = hashlib.sha256(
    json.dumps(
        CONFIG,
        sort_keys=True,
        separators=(",", ":")
    ).encode("utf-8")
).hexdigest()


ENV_FILE = "/opt/prismo-health/config/health-analytics.env"

load_dotenv(ENV_FILE, override=True)


def connect():
    return psycopg.connect(
        host=os.environ["PGHOST"],
        port=os.environ["PGPORT"],
        dbname=os.environ["PGDATABASE"],
        user=os.environ["PGUSER"],
        password=os.environ["PGPASSWORD"]
    )


DAILY_QUERY = """
WITH observations AS (
    SELECT
        (recorded_at AT TIME ZONE %(timezone)s)::date AS metric_date,
        glucose_mg_dl,
        range_status
    FROM core.glucose_observations
    WHERE observation_type = 'cgm'
      AND quality_status = 'observed'
      AND source_system = 'dexcom'
),
daily AS (
    SELECT
        metric_date,

        COUNT(*) AS reading_count,

        COUNT(glucose_mg_dl) AS numeric_reading_count,

        COUNT(*) FILTER (
            WHERE range_status = 'HIGH'
        ) AS high_state_count,

        COUNT(*) FILTER (
            WHERE range_status = 'LOW'
        ) AS low_state_count,

        ROUND(AVG(glucose_mg_dl), 2) AS mean_glucose,

        ROUND(
            PERCENTILE_CONT(0.5)
            WITHIN GROUP (
                ORDER BY glucose_mg_dl
            )::numeric,
            2
        ) AS median_glucose,

        MIN(glucose_mg_dl) AS min_glucose,
        MAX(glucose_mg_dl) AS max_glucose,

        ROUND(
            STDDEV_POP(glucose_mg_dl), 2
        ) AS stddev_glucose,

        COUNT(*) FILTER (
            WHERE glucose_mg_dl BETWEEN %(target_min)s AND %(target_max)s
        ) AS in_range,

        COUNT(*) FILTER (
            WHERE glucose_mg_dl > %(target_max)s
               OR range_status = 'HIGH'
        ) AS above_range,

        COUNT(*) FILTER (
            WHERE glucose_mg_dl < %(target_min)s
               OR range_status = 'LOW'
        ) AS below_range

    FROM observations
    GROUP BY metric_date
)
SELECT
    metric_date,
    reading_count,
    numeric_reading_count,
    high_state_count,
    low_state_count,
    mean_glucose,
    median_glucose,
    min_glucose,
    max_glucose,
    stddev_glucose,

    ROUND(
        100.0 * in_range /
        NULLIF(in_range + above_range + below_range, 0),
        2
    ) AS in_range_pct,

    ROUND(
        100.0 * above_range /
        NULLIF(in_range + above_range + below_range, 0),
        2
    ) AS above_range_pct,

    ROUND(
        100.0 * below_range /
        NULLIF(in_range + above_range + below_range, 0),
        2
    ) AS below_range_pct

FROM daily
ORDER BY metric_date;
"""


SAVE_QUERY = """
INSERT INTO analytics.daily_glucose_metrics (
    metric_date,
    reading_count,
    numeric_reading_count,
    high_state_count,
    low_state_count,
    mean_glucose,
    median_glucose,
    min_glucose,
    max_glucose,
    stddev_glucose,
    observed_in_range_pct,
    observed_above_range_pct,
    observed_below_range_pct,
    methodology_id,
    methodology_version,
    config_sha256,
    calculation_config,
    reporting_timezone,
    source_timezone_verified,
    expected_reading_count,
    observation_coverage_pct,
    validation_status
)
VALUES (
    %s, %s, %s, %s, %s, %s, %s,
    %s, %s, %s, %s, %s, %s, %s,
    %s, %s, %s, %s, %s, %s, %s, %s
)
ON CONFLICT (
    metric_date,
    methodology_id,
    methodology_version,
    config_sha256,
    reporting_timezone
)
DO UPDATE SET
    reading_count = EXCLUDED.reading_count,
    numeric_reading_count = EXCLUDED.numeric_reading_count,
    high_state_count = EXCLUDED.high_state_count,
    low_state_count = EXCLUDED.low_state_count,
    mean_glucose = EXCLUDED.mean_glucose,
    median_glucose = EXCLUDED.median_glucose,
    min_glucose = EXCLUDED.min_glucose,
    max_glucose = EXCLUDED.max_glucose,
    stddev_glucose = EXCLUDED.stddev_glucose,
    observed_in_range_pct = EXCLUDED.observed_in_range_pct,
    observed_above_range_pct = EXCLUDED.observed_above_range_pct,
    observed_below_range_pct = EXCLUDED.observed_below_range_pct,
    expected_reading_count = EXCLUDED.expected_reading_count,
    observation_coverage_pct = EXCLUDED.observation_coverage_pct,
    source_timezone_verified = EXCLUDED.source_timezone_verified,
    validation_status = EXCLUDED.validation_status,
    calculated_at = NOW()
WHERE analytics.daily_glucose_metrics.validation_status = 'experimental';
"""


def expected_readings(day, timezone_name):

    zone = ZoneInfo(timezone_name)

    start = datetime.combine(
        day, datetime.min.time(), tzinfo=zone
    )

    end = datetime.combine(
        day + timedelta(days=1),
        datetime.min.time(),
        tzinfo=zone
    )

    duration = (
        end.astimezone(timezone.utc)
        - start.astimezone(timezone.utc)
    ).total_seconds()

    return int(duration / 300)


def save_results(cur, rows, timezone_name):

    saved = 0

    for row in rows:

        expected = expected_readings(row[0], timezone_name)

        coverage = round(
            100 * row[1] / expected, 2
        )

        values = tuple(row) + (
            CONFIG["methodology"]["id"],
            CONFIG["methodology"]["version"],
            CONFIG_HASH,
            Jsonb(CONFIG),
            timezone_name,
            False,
            expected,
            coverage,
            "experimental"
        )

        cur.execute(SAVE_QUERY, values)
        saved += cur.rowcount

    return saved


def main():

    parser = argparse.ArgumentParser(
        description="Prismo daily glucose analytics preview"
    )

    parser.add_argument(
        "--timezone",
        default=CONFIG["reporting"]["preview_timezone"],
        help="Timezone used to group daily observations"
    )

    parser.add_argument(
        "--save",
        action="store_true",
        help="Save experimental analytical results"
    )

    args = parser.parse_args()

    ZoneInfo(args.timezone)

    print("=" * 65)
    print("PRISMO HEALTH - DAILY GLUCOSE ANALYTICS")
    print("=" * 65)
    print(
        "Mode: Save experimental results"
        if args.save else
        "Mode: Read-only preview"
    )
    print(f"Configuration SHA256: {CONFIG_HASH}")
    print(f"Methodology: {CONFIG['methodology']['id']}")
    print(f"Methodology version: {CONFIG['methodology']['version']}")
    print(f"Methodology status: {CONFIG['methodology']['status']}")
    print(f"Target range: {RANGES['target_minimum']}–{RANGES['target_maximum']} mg/dL")
    print(f"Reporting timezone: {args.timezone}")
    print("WARNING: Source timezone remains unverified.")
    print("Range percentages represent observed readings, not elapsed time.")

    with connect() as conn:

        conn.read_only = not args.save

        with conn.cursor() as cur:

            cur.execute(DAILY_QUERY, {
                "timezone": args.timezone,
                "target_min": RANGES["target_minimum"],
                "target_max": RANGES["target_maximum"]
            })

            rows = cur.fetchall()
            headers = [column.name for column in cur.description]

            saved = 0

            if args.save:
                saved = save_results(
                    cur, rows, args.timezone
                )

            print()
            print(" | ".join(headers))
            print("-" * 100)

            for row in rows:
                print(" | ".join(
                    str(value) if value is not None else "N/A"
                    for value in row
                ))

    print()
    print(f"Days calculated: {len(rows)}")
    print(f"Observations processed: {sum(row[1] for row in rows)}")
    print(f"Numeric observations: {sum(row[2] for row in rows)}")
    print(f"High states: {sum(row[3] for row in rows)}")
    print(f"Low states: {sum(row[4] for row in rows)}")
    print(
        f"Daily metrics inserted or updated: {saved}"
        if args.save else
        "Database changes: None"
    )


if __name__ == "__main__":
    main()
