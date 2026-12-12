"""Experimental model disagreement measurements."""

import statistics


def analyze_agreement(predictions):

    if not predictions:
        raise ValueError("No candidate predictions.")

    lengths = {
        len(values) for values in predictions.values()
    }

    if len(lengths) != 1 or 0 in lengths:
        raise ValueError("Invalid prediction lengths.")

    columns = list(zip(*predictions.values()))

    ensemble = [
        statistics.median(values)
        for values in columns
    ]

    spread = [
        max(values) - min(values)
        for values in columns
    ]

    peaks = [
        max(values)
        for values in predictions.values()
    ]

    return {
        "ensemble": ensemble,
        "lower_candidate": [
            min(values) for values in columns
        ],
        "upper_candidate": [
            max(values) for values in columns
        ],
        "mean_spread": statistics.mean(spread),
        "maximum_spread": max(spread),
        "peak_spread": max(peaks) - min(peaks)
    }
