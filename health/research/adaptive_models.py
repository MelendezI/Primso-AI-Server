"""Experimental adjustable trajectory models."""

import math

from reconstruction_models import slope


def adaptive_hermite(
    before,
    after,
    timestamps,
    ceiling,
    entry_multiplier=1.0,
    exit_multiplier=1.0,
    plateau_factor=0.0
):

    if not 0 <= plateau_factor <= 1:
        raise ValueError("Invalid plateau factor.")

    for multiplier in (entry_multiplier, exit_multiplier):
        if not math.isfinite(multiplier) or multiplier < 0:
            raise ValueError("Invalid slope multiplier.")

    left = before[-1]
    right = after[0]

    duration = (
        right[0] - left[0]
    ).total_seconds() / 60

    if duration <= 0:
        raise ValueError("Invalid interval duration.")

    entry_rate = (
        slope(before[0], before[-1])
        * entry_multiplier
    )

    exit_rate = (
        slope(after[0], after[-1])
        * exit_multiplier
    )

    predictions = []

    for timestamp in timestamps:

        elapsed = (
            timestamp - left[0]
        ).total_seconds() / 60

        t = elapsed / duration

        if not 0 < t < 1:
            raise ValueError("Timestamp outside interval.")

        h00 = 2*t**3 - 3*t**2 + 1
        h10 = t**3 - 2*t**2 + t
        h01 = -2*t**3 + 3*t**2
        h11 = t**3 - t**2

        value = (
            h00 * left[1]
            + h10 * duration * entry_rate
            + h01 * right[1]
            + h11 * duration * exit_rate
        )

        predictions.append(max(ceiling, value))

    if predictions and plateau_factor > 0:

        peak = max(predictions)
        amplitude = peak - ceiling

        if amplitude > 0:

            adjusted = []

            for value in predictions:

                normalized = (
                    value - ceiling
                ) / amplitude

                broadened = (
                    normalized ** (1 - 0.75*plateau_factor)
                )

                adjusted.append(
                    ceiling + amplitude * broadened
                )

            predictions = adjusted

    return predictions
