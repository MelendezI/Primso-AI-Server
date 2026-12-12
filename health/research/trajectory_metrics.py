"""Additional experimental trajectory evaluation."""

from reconstruction_models import evaluate


def area_above_ceiling(values, timestamps, ceiling):

    area = 0.0

    for index in range(1, len(values)):

        minutes = (
            timestamps[index] - timestamps[index-1]
        ).total_seconds() / 60

        left = max(0, values[index-1] - ceiling)
        right = max(0, values[index] - ceiling)

        area += (left + right) / 2 * minutes

    return area


def evaluate_trajectory(
    actual,
    predicted,
    timestamps,
    ceiling
):

    metrics = evaluate(
        actual, predicted, timestamps
    )

    actual_area = area_above_ceiling(
        actual, timestamps, ceiling
    )

    predicted_area = area_above_ceiling(
        predicted, timestamps, ceiling
    )

    metrics["area_error"] = (
        predicted_area - actual_area
    )

    slope_errors = []

    for index in range(1, len(actual)):

        minutes = (
            timestamps[index] - timestamps[index-1]
        ).total_seconds() / 60

        actual_rate = (
            actual[index] - actual[index-1]
        ) / minutes

        predicted_rate = (
            predicted[index] - predicted[index-1]
        ) / minutes

        slope_errors.append(
            abs(predicted_rate - actual_rate)
        )

    metrics["slope_mae"] = (
        sum(slope_errors) / len(slope_errors)
        if slope_errors else 0.0
    )

    metrics["constraint_violations"] = sum(
        value < ceiling for value in predicted
    )

    return metrics
