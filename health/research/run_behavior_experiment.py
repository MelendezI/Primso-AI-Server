#!/usr/bin/env python3

import statistics

from run_adaptive_experiment import (
    get_observations,
    get_cases,
    CEILING
)

from adaptive_models import adaptive_hermite
from reconstruction_models import slope
from trajectory_metrics import evaluate_trajectory


MODELS = {
    "hermite_2": (2, 1.0, 1.0, 0.0),
    "standard": (3, 1.0, 1.0, 0.0),
    "plateau": (3, 1.0, 1.0, 0.65),
    "optimized": (3, 1.0, 1.25, 0.50)
}


def duration_group(minutes):
    if minutes <= 30:
        return "short"
    if minutes <= 60:
        return "medium"
    return "long"


def features(before, hidden, after):

    duration = (
        after[0][0] - before[-1][0]
    ).total_seconds() / 60

    entry = slope(before[-2], before[-1])
    exit_rate = slope(after[0], after[1])

    return {
        "duration": duration,
        "duration_group": duration_group(duration),
        "entry_rate": entry,
        "exit_rate": exit_rate,
        "slope_asymmetry": abs(entry) - abs(exit_rate)
    }


def predict(before, after, times, parameters):

    context, entry, exit_rate, plateau = parameters

    return adaptive_hermite(
        before[-context:],
        after[:context],
        times,
        CEILING,
        entry_multiplier=entry,
        exit_multiplier=exit_rate,
        plateau_factor=plateau
    )


def main():

    cases = get_cases(get_observations())
    results = []

    print("=" * 65)
    print("PRISMO - MODEL BEHAVIOR ANALYSIS")
    print("=" * 65)
    print("Experiment: DD-EXP-005")
    print(f"Research cases: {len(cases)}")

    for number, (before, hidden, after) in enumerate(
        cases, start=1
    ):

        info = features(before, hidden, after)

        times = [row[0] for row in hidden]
        actual = [row[1] for row in hidden]

        metrics = {}

        for name, parameters in MODELS.items():

            predicted = predict(
                before, after, times, parameters
            )

            metrics[name] = evaluate_trajectory(
                actual, predicted, times, CEILING
            )

        winner = min(
            metrics,
            key=lambda name: metrics[name]["mae"]
        )

        results.append((info, metrics))

        print(
            f"Case {number:02d} | "
            f"Duration={info['duration']:.1f}m | "
            f"Entry={info['entry_rate']:+.2f} | "
            f"Exit={info['exit_rate']:+.2f} | "
            f"Retrospective best={winner} | "
            f"MAE={metrics[winner]['mae']:.2f}"
        )

    print()
    print("=" * 65)
    print("PERFORMANCE BY DURATION")
    print("=" * 65)

    for group in ("short", "medium", "long"):

        subset = [
            metrics
            for info, metrics in results
            if info["duration_group"] == group
        ]

        print(f"\nGroup: {group}")
        print(f"Cases: {len(subset)}")

        if not subset:
            continue

        for name in MODELS:

            mae = statistics.mean(
                case[name]["mae"]
                for case in subset
            )

            peak = statistics.mean(
                abs(case[name]["peak_error"])
                for case in subset
            )

            print(
                f"  {name:12s} "
                f"MAE={mae:6.2f} "
                f"Peak error={peak:6.2f}"
            )

    print()
    print("Model selection rules created: None")
    print("Database changes: None")
    print("Medical use: Prohibited")


if __name__ == "__main__":
    main()
