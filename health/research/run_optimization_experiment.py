#!/usr/bin/env python3

import itertools
import statistics
import tomllib

from pathlib import Path

from run_adaptive_experiment import (
    get_observations,
    get_cases,
    CEILING
)

from adaptive_models import adaptive_hermite
from trajectory_metrics import evaluate_trajectory


ROOT = Path(__file__).resolve().parent.parent

with (ROOT / "config/optimization_experiment.toml").open("rb") as f:
    CONFIG = tomllib.load(f)


def score(cases, parameters):

    context, entry, exit_rate, plateau = parameters

    results = []

    for before, hidden, after in cases:

        timestamps = [row[0] for row in hidden]

        predicted = adaptive_hermite(
            before[-context:],
            after[:context],
            timestamps,
            CEILING,
            entry_multiplier=entry,
            exit_multiplier=exit_rate,
            plateau_factor=plateau
        )

        actual = [row[1] for row in hidden]

        results.append(
            evaluate_trajectory(
                actual,
                predicted,
                timestamps,
                CEILING
            )
        )

    return {
        "mae": statistics.mean(r["mae"] for r in results),
        "rmse": statistics.mean(r["rmse"] for r in results),
        "bias": statistics.mean(r["bias"] for r in results),
        "peak_error": statistics.mean(
            abs(r["peak_error"]) for r in results
        ),
        "timing_error": statistics.mean(
            r["peak_time_error_minutes"] for r in results
        ),
        "area_error": statistics.mean(
            abs(r["area_error"]) for r in results
        ),
        "worst_peak_error": max(
            abs(r["peak_error"]) for r in results
        )
    }


def display(parameters, metrics):

    context, entry, exit_rate, plateau = parameters

    print(
        f"Context={context} "
        f"Entry={entry:.2f} "
        f"Exit={exit_rate:.2f} "
        f"Plateau={plateau:.2f}"
    )

    for name, value in metrics.items():
        print(f"  {name}: {value:.2f}")


def main():

    if any(CONFIG["integrity"].values()):
        raise ValueError("Unsupported integrity settings.")

    cases = get_cases(get_observations())

    cases.sort(key=lambda case: case[1][0][0])

    fraction = CONFIG["evaluation"]["development_fraction"]

    if not 0 < fraction < 1:
        raise ValueError("Invalid development fraction.")

    split = int(len(cases) * fraction)

    development = cases[:split]
    evaluation = cases[split:]

    # Avoid overlapping observations between subsets.
    cutoff = development[-1][2][-1][0]

    evaluation = [
        case for case in evaluation
        if case[0][0][0] > cutoff
    ]

    if not development or not evaluation:
        raise RuntimeError("Insufficient separated cases.")

    search = CONFIG["search"]

    combinations = list(itertools.product(
        search["context_sizes"],
        search["entry_multipliers"],
        search["exit_multipliers"],
        search["plateau_factors"]
    ))

    print("=" * 65)
    print("PRISMO - AUTOMATED PARAMETER OPTIMIZATION")
    print("=" * 65)

    print(f"Experiment: {CONFIG['experiment']['id']}")
    print(f"Total cases: {len(cases)}")
    print(f"Development cases: {len(development)}")
    print(f"Evaluation cases: {len(evaluation)}")
    print(f"Parameter combinations: {len(combinations)}")

    ranked = []

    for parameters in combinations:

        metrics = score(development, parameters)

        ranked.append((parameters, metrics))

    ranking_metric = CONFIG["evaluation"]["ranking_metric"]

    ranked.sort(key=lambda item: item[1][ranking_metric])

    print()
    print("TOP DEVELOPMENT CONFIGURATIONS")

    for number, (parameters, metrics) in enumerate(
        ranked[:CONFIG["evaluation"]["top_results"]],
        start=1
    ):

        print(f"\nRank {number}")
        display(parameters, metrics)

    winner = ranked[0][0]

    baselines = {
        "hermite_2": (2, 1.0, 1.0, 0.0),
        "standard": (3, 1.0, 1.0, 0.0),
        "plateau": (3, 1.0, 1.0, 0.65),
        "optimized": winner
    }

    print()
    print("=" * 65)
    print("SEPARATE SUBSET EVALUATION")
    print("=" * 65)

    for name, parameters in baselines.items():

        print(f"\nModel: {name}")

        display(
            parameters,
            score(evaluation, parameters)
        )

    print()
    print("Production configuration changes: None")
    print("Database changes: None")
    print("Medical use: Prohibited")


if __name__ == "__main__":
    main()
