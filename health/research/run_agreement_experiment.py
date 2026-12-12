#!/usr/bin/env python3

import statistics
import tomllib
from pathlib import Path

from run_behavior_experiment import (
    MODELS,
    predict,
    get_cases,
    get_observations,
    CEILING
)

from model_agreement import analyze_agreement
from trajectory_metrics import evaluate_trajectory


ROOT = Path(__file__).resolve().parent.parent

with (ROOT / "config/agreement_experiment.toml").open("rb") as f:
    CONFIG = tomllib.load(f)


def correlation(x, y):

    if len(x) < 2:
        return None

    if len(set(x)) < 2 or len(set(y)) < 2:
        return None

    return statistics.correlation(x, y)


def main():

    if any(CONFIG["integrity"].values()):
        raise ValueError("Unsupported integrity settings.")

    if CONFIG["analysis"]["ensemble_method"] != "median":
        raise ValueError("Unsupported ensemble method.")

    cases = get_cases(get_observations())

    if not cases:
        raise RuntimeError("No eligible research cases.")

    results = []
    model_results = {
        name: [] for name in MODELS
    }

    print("=" * 65)
    print("PRISMO - MODEL AGREEMENT ANALYSIS")
    print("=" * 65)
    print(f"Experiment: {CONFIG['experiment']['id']}")
    print(f"Research cases: {len(cases)}")

    for number, (before, hidden, after) in enumerate(
        cases, start=1
    ):

        times = [row[0] for row in hidden]
        actual = [row[1] for row in hidden]

        predictions = {
            name: predict(
                before, after, times, parameters
            )
            for name, parameters in MODELS.items()
        }

        agreement = analyze_agreement(predictions)

        metrics = evaluate_trajectory(
            actual,
            agreement["ensemble"],
            times,
            CEILING
        )

        for name, values in predictions.items():

            model_results[name].append(
                evaluate_trajectory(
                    actual, values, times, CEILING
                )
            )

        coverage = sum(
            low <= value <= high
            for low, value, high in zip(
                agreement["lower_candidate"],
                actual,
                agreement["upper_candidate"]
            )
        ) / len(actual)

        results.append({
            **metrics,
            "mean_spread": agreement["mean_spread"],
            "peak_spread": agreement["peak_spread"],
            "candidate_coverage": coverage
        })

        print(
            f"Case {number:02d} | "
            f"Spread={agreement['mean_spread']:.2f} | "
            f"Peak spread={agreement['peak_spread']:.2f} | "
            f"Ensemble MAE={metrics['mae']:.2f} | "
            f"Coverage={coverage*100:.1f}%"
        )

    print()
    print("=" * 65)
    print("ENSEMBLE PERFORMANCE")
    print("=" * 65)

    model_results["median_ensemble"] = results

    for name, metrics in model_results.items():

        mae = statistics.mean(
            row["mae"] for row in metrics
        )

        peak = statistics.mean(
            abs(row["peak_error"]) for row in metrics
        )

        print(
            f"{name:18s} "
            f"MAE={mae:6.2f} "
            f"Peak error={peak:6.2f}"
        )

    print()
    print("MODEL DISAGREEMENT ANALYSIS")

    comparisons = {
        "Mean spread vs ensemble MAE": (
            [r["mean_spread"] for r in results],
            [r["mae"] for r in results]
        ),
        "Peak spread vs absolute peak error": (
            [r["peak_spread"] for r in results],
            [abs(r["peak_error"]) for r in results]
        )
    }

    for name, (x, y) in comparisons.items():

        value = correlation(x, y)

        print(
            f"{name}: "
            + (
                f"{value:.4f}"
                if value is not None
                else "Undefined"
            )
        )

    coverage = statistics.mean(
        r["candidate_coverage"] for r in results
    )

    print(f"Mean case candidate coverage: {coverage*100:.2f}%")

    print()
    print("Statistical confidence interval: Not established")
    print("Automatic selection rules: None")
    print("Database changes: None")
    print("Medical use: Prohibited")


if __name__ == "__main__":
    main()
