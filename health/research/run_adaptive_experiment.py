#!/usr/bin/env python3

import statistics
import tomllib
from pathlib import Path

from run_context_experiment import (
    get_observations,
    find_episodes,
    eligible,
    CEILING
)

from adaptive_models import adaptive_hermite
from trajectory_metrics import evaluate_trajectory


ROOT = Path(__file__).resolve().parent.parent

with (ROOT / "config/adaptive_experiment.toml").open("rb") as f:
    CONFIG = tomllib.load(f)

CONTEXT = CONFIG["context"]["observations_per_side"]


def get_cases(rows):

    cases = []

    for start, end in find_episodes(rows):

        if not eligible(rows, start, end, CONTEXT):
            continue

        before = rows[start-CONTEXT:start]
        hidden = rows[start:end]
        after = rows[end:end+CONTEXT]

        if any(
            row[1] > CEILING
            for row in before + after
        ):
            continue

        cases.append((before, hidden, after))

    return cases


def summarize(name, results):

    print()
    print(f"Model: {name}")
    print(f"Cases evaluated: {len(results)}")

    metrics = (
        ("mae", "Mean case MAE"),
        ("rmse", "Mean case RMSE"),
        ("bias", "Mean case bias"),
        ("slope_mae", "Mean slope error"),
        ("peak_time_error_minutes", "Mean peak timing error")
    )

    for key, label in metrics:

        value = statistics.mean(
            row[key] for row in results
        )

        print(f"{label}: {value:.2f}")

    for key, label in (
        ("peak_error", "Mean absolute peak error"),
        ("area_error", "Mean absolute area error")
    ):

        value = statistics.mean(
            abs(row[key]) for row in results
        )

        print(f"{label}: {value:.2f}")

    print(
        "Worst absolute peak error:",
        f"{max(abs(r['peak_error']) for r in results):.2f}"
    )

    print(
        "Constraint violations:",
        sum(r["constraint_violations"] for r in results)
    )


def main():

    if any(CONFIG["integrity"].values()):
        raise ValueError("Unsupported integrity settings.")

    if CONTEXT < 3:
        raise ValueError("At least three context points required.")

    rows = get_observations()
    cases = get_cases(rows)

    if not cases:
        raise RuntimeError("No eligible research cases.")

    results = {
        "flat_ceiling": [],
        "hermite_2": []
    }

    for name in CONFIG["models"]:
        results[name] = []

    print("=" * 65)
    print("PRISMO - ADAPTIVE TRAJECTORY EXPERIMENT")
    print("=" * 65)

    print(f"Experiment: {CONFIG['experiment']['id']}")
    print(f"Artificial ceiling: {CEILING}")
    print(f"Research cases: {len(cases)}")

    for before, hidden, after in cases:

        timestamps = [row[0] for row in hidden]
        actual = [row[1] for row in hidden]

        predictions = {
            "flat_ceiling": [CEILING] * len(hidden),
            "hermite_2": adaptive_hermite(
                before[-2:],
                after[:2],
                timestamps,
                CEILING
            )
        }

        for name, settings in CONFIG["models"].items():

            predictions[name] = adaptive_hermite(
                before,
                after,
                timestamps,
                CEILING,
                **settings
            )

        for name, values in predictions.items():

            results[name].append(
                evaluate_trajectory(
                    actual,
                    values,
                    timestamps,
                    CEILING
                )
            )

    print()
    print("=" * 65)
    print("MODEL PERFORMANCE")
    print("=" * 65)

    for name, metrics in results.items():
        summarize(name, metrics)

    print()
    print("Database changes: None")
    print("Synthetic estimates persisted: None")
    print("Medical use: Prohibited")


if __name__ == "__main__":
    main()
