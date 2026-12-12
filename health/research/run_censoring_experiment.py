#!/usr/bin/env python3

import os
import tomllib
import statistics
from pathlib import Path

import psycopg
from dotenv import load_dotenv

from reconstruction_models import reconstruct, evaluate


ROOT = Path(__file__).resolve().parent.parent

with (ROOT / "config/reconstruction_experiment.toml").open("rb") as f:
    CONFIG = tomllib.load(f)

load_dotenv(
    "/opt/prismo-health/config/health-analytics.env",
    override=True
)

CEILING = CONFIG["censoring"]["upper_limit"]
MINIMUM = CONFIG["censoring"]["minimum_hidden_readings"]
MAXIMUM = CONFIG["censoring"]["maximum_hidden_readings"]

CONTEXT = CONFIG["context"]["observations_per_side"]
MIN_SPACING = CONFIG["context"]["minimum_interval_seconds"]
MAX_SPACING = CONFIG["context"]["maximum_interval_seconds"]


def get_observations():
    with psycopg.connect(
        host=os.environ["PGHOST"],
        port=os.environ["PGPORT"],
        dbname=os.environ["PGDATABASE"],
        user=os.environ["PGUSER"],
        password=os.environ["PGPASSWORD"]
    ) as conn:

        conn.read_only = True

        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    recorded_at,
                    glucose_mg_dl,
                    range_status
                FROM core.glucose_observations
                WHERE source_system = 'dexcom'
                  AND observation_type = 'cgm'
                  AND quality_status = 'observed'
                ORDER BY recorded_at, observation_id
            """)

            return [
                (
                    timestamp,
                    float(glucose) if glucose is not None else None,
                    state
                )
                for timestamp, glucose, state in cur.fetchall()
            ]


def continuous(rows):
    return all(
        MIN_SPACING <=
        (current[0] - previous[0]).total_seconds()
        <= MAX_SPACING
        for previous, current in zip(rows, rows[1:])
    )


def numeric(row):
    return row[1] is not None and row[2] is None


def above_ceiling(row):
    return numeric(row) and row[1] > CEILING


def find_candidates(rows):
    candidates = []
    index = 0

    while index < len(rows):

        if not above_ceiling(rows[index]):
            index += 1
            continue

        start = index
        index += 1

        while index < len(rows):
            if not above_ceiling(rows[index]):
                break

            if not continuous(rows[index-1:index+1]):
                break

            index += 1

        end = index
        count = end - start

        if not MINIMUM <= count <= MAXIMUM:
            continue

        if start < CONTEXT or end + CONTEXT > len(rows):
            continue

        before = rows[start-CONTEXT:start]
        hidden = rows[start:end]
        after = rows[end:end+CONTEXT]

        context = before + hidden + after

        if not all(numeric(row) for row in context):
            continue

        if not continuous(context):
            continue

        if before[-1][1] > CEILING:
            continue

        if after[0][1] > CEILING:
            continue

        candidates.append((before, hidden, after))

    return candidates


def main():
    if any(CONFIG["integrity"].values()):
        raise ValueError("Unsupported integrity configuration.")

    observations = get_observations()
    candidates = find_candidates(observations)

    print("=" * 65)
    print("PRISMO - DARK DATA RECONSTRUCTION EXPERIMENT")
    print("=" * 65)

    print(f"Experiment: {CONFIG['experiment']['id']}")
    print(f"Artificial ceiling: {CEILING} mg/dL")
    print(f"Source observations: {len(observations)}")
    print(f"Accepted candidates: {len(candidates)}")
    print("Source timezone: Unverified")
    print("Mode: Experimental, read-only")

    results = {}

    for number, (before, hidden, after) in enumerate(
        candidates, start=1
    ):

        timestamps = [row[0] for row in hidden]

        predictions = reconstruct(
            before,
            after,
            timestamps,
            CEILING
        )

        actual = [row[1] for row in hidden]

        print()
        print(f"CASE {number}: {timestamps[0]}")
        print(f"Hidden observations: {len(hidden)}")
        print(f"Recorded peak: {max(actual):.2f}")

        for model, values in predictions.items():

            if not CONFIG["models"].get(model, False):
                continue

            metrics = evaluate(actual, values, timestamps)

            results.setdefault(model, []).append(metrics)

            print(
                f"  {model:16s}"
                f" MAE={metrics['mae']:6.2f}"
                f" RMSE={metrics['rmse']:6.2f}"
                f" Peak={metrics['predicted_peak']:6.2f}"
                f" Peak error={metrics['peak_error']:+6.2f}"
            )

    print()
    print("=" * 65)
    print("EXPERIMENT SUMMARY")
    print("=" * 65)

    for model, runs in results.items():

        print()
        print(f"Model: {model}")
        print(f"Cases evaluated: {len(runs)}")

        for key in ("mae", "rmse", "bias"):
            average = statistics.mean(r[key] for r in runs)
            print(f"Mean case {key}: {average:.2f}")

        peak_error = statistics.mean(
            abs(r["peak_error"]) for r in runs
        )

        print(f"Mean absolute peak error: {peak_error:.2f}")

    print()
    print("Database changes: None")
    print("Synthetic estimates persisted: None")
    print("Medical use: Prohibited")


if __name__ == "__main__":
    main()
