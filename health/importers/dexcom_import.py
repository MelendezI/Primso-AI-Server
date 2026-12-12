#!/usr/bin/env python3

import csv
import hashlib
import json
import os
import sys
from datetime import datetime
from pathlib import Path

import psycopg
from dotenv import load_dotenv


ENV_FILE = "/opt/prismo-health/config/health-ingest.env"

load_dotenv(ENV_FILE, override=True)


def db_connect():
    return psycopg.connect(
        host=os.environ["PGHOST"],
        port=os.environ["PGPORT"],
        dbname=os.environ["PGDATABASE"],
        user=os.environ["PGUSER"],
        password=os.environ["PGPASSWORD"],
    )


def sha256_file(path):
    digest = hashlib.sha256()

    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            digest.update(chunk)

    return digest.hexdigest()


def clean(value):
    if value is None:
        return None

    value = value.strip()

    return value if value else None


def parse_decimal(value):
    value = clean(value)

    if value is None:
        return None

    try:
        return float(value)
    except ValueError:
        return None


def parse_integer(value):
    value = clean(value)

    if value is None:
        return None

    try:
        return int(float(value))
    except ValueError:
        return None


def parse_timestamp(value):
    value = clean(value)

    if value is None:
        return None

    formats = [
        "%Y-%m-%dT%H:%M:%S",
        "%Y-%m-%d %H:%M:%S",
        "%Y-%m-%dT%H:%M:%S%z",
    ]

    for fmt in formats:
        try:
            return datetime.strptime(value, fmt)
        except ValueError:
            pass

    return None


def make_source_record_id(row):
    components = [
        clean(row.get("Timestamp (YYYY-MM-DDThh:mm:ss)")),
        clean(row.get("Source Device ID")),
        clean(row.get("Transmitter Time (Long Integer)")),
        clean(row.get("Glucose Value (mg/dL)")),
        clean(row.get("Event Type")),
        clean(row.get("Event Subtype")),
    ]

    fingerprint = "|".join("" if x is None else x for x in components)

    return hashlib.sha256(fingerprint.encode("utf-8")).hexdigest()


def main():
    if len(sys.argv) != 2:
        print("Usage:")
        print("  dexcom_import.py <dexcom.csv>")
        sys.exit(1)

    csv_path = Path(sys.argv[1]).expanduser().resolve()

    if not csv_path.exists():
        print(f"ERROR: File does not exist: {csv_path}")
        sys.exit(1)

    file_hash = sha256_file(csv_path)

    stats = {
        "rows_read": 0,
        "raw_rows_stored": 0,
        "egv_rows": 0,
        "numeric_glucose": 0,
        "high": 0,
        "low": 0,
        "duplicate_cgm": 0,
        "metadata_rows": 0,
        "errors": 0,
    }

    with db_connect() as conn:
        with conn.cursor() as cur:

            # Prevent exact same file from being imported twice.
            cur.execute(
                """
                SELECT batch_id, import_status
                FROM raw.import_batches
                WHERE file_sha256 = %s
                """,
                (file_hash,),
            )

            existing = cur.fetchone()

            if existing:
                print(
                    f"File already imported as batch {existing[0]} "
                    f"(status={existing[1]})"
                )
                return

            # Create import batch.
            cur.execute(
                """
                INSERT INTO raw.import_batches
                (
                    source_type,
                    source_filename,
                    file_sha256,
                    import_status,
                    notes
                )
                VALUES
                (
                    'dexcom_clarity_csv',
                    %s,
                    %s,
                    'processing',
                    'Imported by dexcom_import.py'
                )
                RETURNING batch_id
                """,
                (csv_path.name, file_hash),
            )

            batch_id = cur.fetchone()[0]

            print(f"Created import batch: {batch_id}")

            try:
                with open(
                    csv_path,
                    "r",
                    encoding="utf-8-sig",
                    newline=""
                ) as csvfile:

                    reader = csv.DictReader(csvfile)

                    for row_index, row in enumerate(reader, start=1):
                        stats["rows_read"] += 1

                        try:
                            timestamp = parse_timestamp(
                                row.get("Timestamp (YYYY-MM-DDThh:mm:ss)")
                            )

                            event_type = clean(
                                row.get("Event Type")
                            )

                            event_subtype = clean(
                                row.get("Event Subtype")
                            )

                            glucose_raw = clean(
                                row.get("Glucose Value (mg/dL)")
                            )

                            source_device_id = clean(
                                row.get("Source Device ID")
                            )

                            transmitter_time = parse_integer(
                                row.get(
                                    "Transmitter Time (Long Integer)"
                                )
                            )

                            # Preserve every original vendor row.
                            cur.execute(
                                """
                                INSERT INTO raw.dexcom_records
                                (
                                    batch_id,
                                    source_row_index,
                                    recorded_at,
                                    event_type,
                                    event_subtype,
                                    patient_info,
                                    device_info,
                                    source_device_id,
                                    glucose_value_raw,
                                    insulin_value_u,
                                    carb_value_grams,
                                    duration,
                                    glucose_rate_change,
                                    transmitter_time,
                                    transmitter_id,
                                    raw_payload
                                )
                                VALUES
                                (
                                    %s, %s, %s, %s, %s,
                                    %s, %s, %s, %s,
                                    %s, %s, NULL, %s,
                                    %s, %s, %s
                                )
                                """,
                                (
                                    batch_id,
                                    row_index,
                                    timestamp,
                                    event_type,
                                    event_subtype,
                                    clean(row.get("Patient Info")),
                                    clean(row.get("Device Info")),
                                    source_device_id,
                                    glucose_raw,
                                    parse_decimal(
                                        row.get("Insulin Value (u)")
                                    ),
                                    parse_decimal(
                                        row.get(
                                            "Carb Value (grams)"
                                        )
                                    ),
                                    parse_decimal(
                                        row.get(
                                            "Glucose Rate of Change (mg/dL/min)"
                                        )
                                    ),
                                    transmitter_time,
                                    clean(
                                        row.get("Transmitter ID")
                                    ),
                                    json.dumps(row),
                                ),
                            )

                            stats["raw_rows_stored"] += 1

                            if event_type != "EGV":
                                stats["metadata_rows"] += 1
                                continue

                            stats["egv_rows"] += 1

                            glucose_numeric = None
                            display_value = glucose_raw
                            range_status = None

                            if glucose_raw:
                                try:
                                    glucose_numeric = float(
                                        glucose_raw
                                    )
                                    stats[
                                        "numeric_glucose"
                                    ] += 1

                                except ValueError:
                                    if glucose_raw.lower() == "high":
                                        range_status = "HIGH"
                                        stats["high"] += 1

                                    elif glucose_raw.lower() == "low":
                                        range_status = "LOW"
                                        stats["low"] += 1

                            if timestamp is None:
                                stats["errors"] += 1
                                continue

                            source_record_id = (
                                make_source_record_id(row)
                            )

                            cur.execute(
                                """
                                INSERT INTO raw.cgm_readings
                                (
                                    batch_id,
                                    source,
                                    source_record_id,
                                    recorded_at,
                                    glucose_mg_dl,
                                    glucose_display_value,
                                    range_status,
                                    source_device_id,
                                    transmitter_time,
                                    trend,
                                    raw_payload
                                )
                                VALUES
                                (
                                    %s,
                                    'dexcom',
                                    %s,
                                    %s,
                                    %s,
                                    %s,
                                    %s,
                                    %s,
                                    %s,
                                    %s,
                                    %s
                                )
                                ON CONFLICT
                                (
                                    source,
                                    source_record_id
                                )
                                WHERE source_record_id IS NOT NULL
                                DO NOTHING
                                """,
                                (
                                    batch_id,
                                    source_record_id,
                                    timestamp,
                                    glucose_numeric,
                                    display_value,
                                    range_status,
                                    source_device_id,
                                    transmitter_time,
                                    event_subtype,
                                    json.dumps(row),
                                ),
                            )

                            if cur.rowcount == 0:
                                stats["duplicate_cgm"] += 1

                        except Exception as row_error:
                            stats["errors"] += 1

                            print(
                                f"Row {row_index} error: "
                                f"{row_error}"
                            )

                final_status = "completed" if stats["errors"] == 0 else "failed"

                cur.execute(
                    """
                    UPDATE raw.import_batches
                    SET
                        record_count = %s,
                        import_status = %s,
                        completed_at = NOW(),
                        notes = %s
                    WHERE batch_id = %s
                    """,
                    (
                        stats["rows_read"],
                        final_status,
                        json.dumps(stats),
                        batch_id,
                    ),
                )

                conn.commit()

            except Exception as import_error:
                conn.rollback()

                with conn.cursor() as error_cur:
                    error_cur.execute(
                        """
                        UPDATE raw.import_batches
                        SET
                            import_status = 'failed',
                            completed_at = NOW(),
                            notes = %s
                        WHERE batch_id = %s
                        """,
                        (
                            str(import_error),
                            batch_id,
                        ),
                    )

                conn.commit()

                raise

    print()
    print("Dexcom Import Complete")
    print("----------------------")
    print(f"Batch ID:          {batch_id}")
    print(f"File:              {csv_path.name}")
    print(f"SHA256:            {file_hash}")
    print()
    print(f"Rows read:         {stats['rows_read']}")
    print(
        f"Raw rows stored:   {stats['raw_rows_stored']}"
    )
    print(f"EGV rows:          {stats['egv_rows']}")
    print(
        f"Numeric glucose:   {stats['numeric_glucose']}"
    )
    print(f"High:              {stats['high']}")
    print(f"Low:               {stats['low']}")
    print(
        f"Duplicate CGM:     {stats['duplicate_cgm']}"
    )
    print(
        f"Metadata rows:     {stats['metadata_rows']}"
    )
    print(f"Errors:            {stats['errors']}")


if __name__ == "__main__":
    main()
