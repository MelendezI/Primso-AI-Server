#!/usr/bin/env python3

import os
import sys

import psycopg
from dotenv import load_dotenv


ENV_FILE = "/opt/prismo-health/config/health-normalizer.env"

load_dotenv(ENV_FILE, override=True)


def db_connect():
    return psycopg.connect(
        host=os.environ["PGHOST"],
        port=os.environ["PGPORT"],
        dbname=os.environ["PGDATABASE"],
        user=os.environ["PGUSER"],
        password=os.environ["PGPASSWORD"],
    )


def main():
    if len(sys.argv) > 2:
        print("Usage:")
        print("  normalize_glucose.py")
        print("  normalize_glucose.py <batch_id>")
        sys.exit(1)

    batch_id = None

    if len(sys.argv) == 2:
        try:
            batch_id = int(sys.argv[1])
        except ValueError:
            print("ERROR: batch_id must be a number.")
            sys.exit(1)

    stats = {
        "selected": 0,
        "inserted": 0,
        "duplicates": 0,
    }

    with db_connect() as conn:
        with conn.cursor() as cur:

            query = """
                SELECT
                    c.raw_id,
                    c.source,
                    c.source_record_id,
                    c.recorded_at,
                    c.glucose_mg_dl,
                    c.glucose_display_value,
                    c.range_status,
                    c.source_device_id,
                    c.batch_id
                FROM raw.cgm_readings c
                JOIN raw.import_batches b
                    ON b.batch_id = c.batch_id
                WHERE b.import_status = 'completed'
            """

            params = []

            if batch_id is not None:
                query += """
                    AND c.batch_id = %s
                """
                params.append(batch_id)

            query += """
                ORDER BY c.recorded_at, c.raw_id
            """

            cur.execute(query, params)

            rows = cur.fetchall()

            stats["selected"] = len(rows)

            for row in rows:
                (
                    raw_id,
                    source,
                    source_record_id,
                    recorded_at,
                    glucose_mg_dl,
                    display_value,
                    range_status,
                    source_device_id,
                    source_batch_id,
                ) = row

                source_vendor = (
                    "Dexcom"
                    if source.lower() == "dexcom"
                    else source
                )

                cur.execute(
                    """
                    INSERT INTO core.glucose_observations
                    (
                        recorded_at,
                        glucose_mg_dl,
                        display_value,
                        observation_type,
                        source_vendor,
                        source_system,
                        source_device_id,
                        source_record_id,
                        range_status,
                        quality_status,
                        raw_source_table,
                        raw_source_record_id
                    )
                    VALUES
                    (
                        %s,
                        %s,
                        %s,
                        'cgm',
                        %s,
                        %s,
                        %s,
                        %s,
                        %s,
                        'observed',
                        'raw.cgm_readings',
                        %s
                    )
                    ON CONFLICT
                    (
                        source_system,
                        source_record_id
                    )
                    WHERE source_record_id IS NOT NULL
                    DO NOTHING
                    """,
                    (
                        recorded_at,
                        glucose_mg_dl,
                        display_value,
                        source_vendor,
                        source,
                        source_device_id,
                        source_record_id,
                        range_status,
                        raw_id,
                    ),
                )

                if cur.rowcount == 1:
                    stats["inserted"] += 1
                else:
                    stats["duplicates"] += 1

        conn.commit()

    print()
    print("Prismo Glucose Normalization Complete")
    print("-------------------------------------")

    if batch_id is not None:
        print(f"Batch:       {batch_id}")
    else:
        print("Batch:       all completed batches")

    print(f"Selected:    {stats['selected']}")
    print(f"Inserted:    {stats['inserted']}")
    print(f"Duplicates:  {stats['duplicates']}")


if __name__ == "__main__":
    main()
