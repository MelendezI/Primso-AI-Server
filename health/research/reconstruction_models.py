"""Experimental glucose reconstruction models."""

import math


def slope(first, last):
    minutes = (last[0] - first[0]).total_seconds() / 60

    if minutes <= 0:
        raise ValueError("Invalid observation spacing.")

    return (last[1] - first[1]) / minutes


def reconstruct(before, after, timestamps, ceiling):
    left = before[-1]
    right = after[0]

    duration = (
        right[0] - left[0]
    ).total_seconds() / 60

    if duration <= 0:
        raise ValueError("Invalid reconstruction interval.")

    entry_rate = slope(before[0], before[-1])
    exit_rate = slope(after[0], after[-1])

    models = {
        "flat_ceiling": [],
        "linear": [],
        "cubic_hermite": []
    }

    for timestamp in timestamps:
        elapsed = (
            timestamp - left[0]
        ).total_seconds() / 60

        t = elapsed / duration

        linear = left[1] + t * (right[1] - left[1])

        h00 = 2*t**3 - 3*t**2 + 1
        h10 = t**3 - 2*t**2 + t
        h01 = -2*t**3 + 3*t**2
        h11 = t**3 - t**2

        hermite = (
            h00 * left[1]
            + h10 * duration * entry_rate
            + h01 * right[1]
            + h11 * duration * exit_rate
        )

        models["flat_ceiling"].append(ceiling)
        models["linear"].append(max(ceiling, linear))
        models["cubic_hermite"].append(max(ceiling, hermite))

    return models


def evaluate(actual, predicted, timestamps):
    if not actual or len(actual) != len(predicted):
        raise ValueError("Invalid evaluation dataset.")

    errors = [
        prediction - truth
        for truth, prediction in zip(actual, predicted)
    ]

    count = len(errors)

    mae = sum(abs(e) for e in errors) / count
    rmse = math.sqrt(sum(e**2 for e in errors) / count)
    bias = sum(errors) / count

    actual_peak = max(actual)
    predicted_peak = max(predicted)

    actual_peak_time = timestamps[actual.index(actual_peak)]
    predicted_peak_time = timestamps[predicted.index(predicted_peak)]

    return {
        "mae": mae,
        "rmse": rmse,
        "bias": bias,
        "actual_peak": actual_peak,
        "predicted_peak": predicted_peak,
        "peak_error": predicted_peak - actual_peak,
        "peak_time_error_minutes": abs(
            (predicted_peak_time - actual_peak_time)
            .total_seconds() / 60
        )
    }
