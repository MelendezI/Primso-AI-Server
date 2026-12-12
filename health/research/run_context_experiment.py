#!/usr/bin/env python3

import tomllib
import statistics
from pathlib import Path

from run_censoring_experiment import get_observations
from reconstruction_models import reconstruct, evaluate


ROOT = Path(__file__).resolve().parent.parent

with (ROOT / "config/context_experiment.toml").open("rb") as f:
    CONFIG = tomllib.load(f)

CEILING = CONFIG["censoring"]["upper_limit"]
MINIMUM = CONFIG["censoring"]["minimum_hidden_readings"]
MAXIMUM = CONFIG["censoring"]["maximum_hidden_readings"]

WINDOWS = CONFIG["context"]["window_sizes"]
MIN_SPACING = CONFIG["context"]["minimum_interval_seconds"]
MAX_SPACING = CONFIG["context"]["maximum_interval_seconds"]


def numeric(row):
    return row[1] is not None and row[2] is None


def above(row):
    return numeric(row) and row[1] > CEILING


def continuous(rows):
    return all(
        MIN_SPACING <=
        (b[0] - a[0]).total_seconds()
        <= MAX_SPACING
        for a, b in zip(rows, rows[1:])
    )


def find_episodes(rows):

    episodes = []
    index = 0

    while index < len(rows):

        if not above(rows[index]):
            index += 1
            continue

        start = index
        index += 1

        while index < len(rows):
            if not above(rows[index]):
                break

            if not continuous(rows[index-1:index+1]):
                break

            index += 1

        end = index

        if MINIMUM <= end-start <= MAXIMUM:
            episodes.append((start, end))

    return episodes


def eligible(rows, start, end, window):

    if start < window or end + window > len(rows):
        return False

    context = rows[start-window:end+window]

    if not all(numeric(row) for row in context):
        return False

    if not continuous(context):
        return False

    if rows[start-1][1] > CEILING:
        return False

    if rows[end][1] > CEILING:
        return False

    return True


def summarize(name, results):

    print()
    print(f"Model: {name}")
    print(f"Cases evaluated: {len(results)}")

    if not results:
        print("Insufficient eligible cases.")
        return

    for metric in ("mae", "rmse", "bias"):
        value = statistics.mean(
            r[metric] for r in results
        )
        print(f"Mean case {metric}: {value:.2f}")

    peak_error = statistics.mean(
        abs(r["peak_error"]) for r in results
    )

    print(f"Mean absolute peak error: {peak_error:.2f}")

    worst = max(abs(r["peak_error"]) for r in results)

    print(f"Worst absolute peak error: {worst:.2f}")


def main():

    if any(CONFIG["integrity"].values()):
        raise ValueError("Unsupported integrity configuration.")

    if not WINDOWS or any(
        type(w) is not int or w < 2 for w in WINDOWS
    ):
        raise ValueError("Invalid context windows.")

    rows = get_observations()
    episodes = find_episodes(rows)

    common = [
        (start, end)
        for start, end in episodes
        if all(
            eligible(rows, start, end, window)
            for window in WINDOWS
        )
    ]

    print("=" * 65)
    print("PRISMO - CONTEXT OPTIMIZATION EXPERIMENT")
    print("=" * 65)

    print(f"Experiment: {CONFIG['experiment']['id']}")
    print(f"Artificial ceiling: {CEILING}")
    print(f"Source observations: {len(rows)}")
    print(f"Common comparison cases: {len(common)}")

    print()
    print("INDIVIDUAL MODEL ELIGIBILITY")

    for window in WINDOWS:

        count = sum(
            eligible(rows, start, end, window)
            for start, end in episodes
        )

        print(f"Hermite-{window}: {count}")

    results = {"flat_ceiling": []}

    for window in WINDOWS:
        results[f"hermite_{window}"] = []

    for start, end in common:

        hidden = rows[start:end]
        timestamps = [row[0] for row in hidden]
        actual = [row[1] for row in hidden]

        results["flat_ceiling"].append(
            evaluate(
                actual,
                [CEILING] * len(hidden),
                timestamps
            )
        )

        for window in WINDOWS:

            before = rows[start-window:start]
            after = rows[end:end+window]

            predictions = reconstruct(
                before,
                after,
                timestamps,
                CEILING
            )

            metrics = evaluate(
                actual,
                predictions["cubic_hermite"],
                timestamps
            )

            results[f"hermite_{window}"].append(metrics)

    print()
    print("=" * 65)
    print("COMMON CASE PERFORMANCE")
    print("=" * 65)

    for name, runs in results.items():
        summarize(name, runs)

    print()
    print("Database changes: None")
    print("Synthetic estimates persisted: None")
    print("Medical use: Prohibited")


if __name__ == "__main__":
    main()
