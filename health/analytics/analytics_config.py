from pathlib import Path
from zoneinfo import ZoneInfo
import tomllib
import math


CONFIG_PATH = (
    Path(__file__).resolve().parent.parent
    / "config"
    / "glucose_analytics.toml"
)


def load_config():

    with CONFIG_PATH.open("rb") as file:
        config = tomllib.load(file)

    ranges = config["glucose_ranges"]

    thresholds = [
        ranges["very_low_below"],
        ranges["target_minimum"],
        ranges["target_maximum"],
        ranges["very_high_above"]
    ]

    if any(
        type(value) not in (int, float)
        or not math.isfinite(value)
        or value <= 0
        for value in thresholds
    ):
        raise ValueError("Invalid glucose thresholds.")

    if not all(
        lower < upper
        for lower, upper in zip(thresholds, thresholds[1:])
    ):
        raise ValueError(
            "Glucose thresholds must be strictly increasing."
        )

    if ranges["unit"] != "mg/dL":
        raise ValueError("Unsupported glucose unit.")

    if config["statistics"]["standard_deviation"] != "population":
        raise ValueError("Unsupported standard deviation method.")

    if config["statistics"]["numeric_statistics"] != "numeric_observations_only":
        raise ValueError("Unsupported numeric statistics method.")

    if config["statistics"]["range_percentages"] != "observed_readings":
        raise ValueError("Unsupported range percentage method.")

    quality = config["data_quality"]

    if quality["estimate_missing_values"] is not False:
        raise ValueError("Missing-value estimation is not supported.")

    if quality["include_high_low_states"] is not True:
        raise ValueError("Excluding High/Low states is not supported.")

    if quality["require_verified_source_timezone"] is not True:
        raise ValueError("Source timezone verification is required.")

    ZoneInfo(config["reporting"]["preferred_timezone"])
    ZoneInfo(config["reporting"]["preview_timezone"])

    return config


if __name__ == "__main__":

    config = load_config()

    print("Prismo analytics configuration")
    print("=" * 40)

    for section, values in config.items():

        print(f"\n[{section}]")

        for key, value in values.items():
            print(f"{key}: {value}")

    print("\n[SUCCESS] Configuration validated.")
