#!/usr/bin/env python3

import csv
import sys
from collections import Counter
from pathlib import Path


def clean(value):
    if value is None:
        return None
    value = value.strip()
    return value if value else None


def main():
    if len(sys.argv) != 2:
        print("Usage:")
        print("  inspect_dexcom.py <dexcom.csv>")
        sys.exit(1)

    path = Path(sys.argv[1]).expanduser().resolve()

    if not path.exists():
        print(f"ERROR: File not found: {path}")
        sys.exit(1)

    print()
    print("PRISMO DEXCOM CSV INSPECTOR")
    print("===========================")
    print(f"File: {path}")
    print(f"Size: {path.stat().st_size:,} bytes")

    with open(path, "r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)

        if not reader.fieldnames:
            print("ERROR: No CSV headers detected.")
            sys.exit(1)

        print()
        print("HEADERS")
        print("-------")

        for number, header in enumerate(reader.fieldnames, start=1):
            print(f"{number:02d}. {repr(header)}")

        event_types = Counter()
        event_subtypes = Counter()
        glucose_values = Counter()

        total_rows = 0
        rows_with_timestamp = 0

        samples = []

        for row in reader:
            total_rows += 1

            event_type = clean(row.get("Event Type"))
            event_subtype = clean(row.get("Event Subtype"))
            glucose = clean(row.get("Glucose Value (mg/dL)"))
            timestamp = clean(row.get("Timestamp (YYYY-MM-DDThh:mm:ss)"))

            if timestamp:
                rows_with_timestamp += 1

            event_types[event_type or "<blank>"] += 1

            if event_subtype:
                event_subtypes[event_subtype] += 1

            if glucose:
                glucose_values[glucose] += 1

            if len(samples) < 5:
                samples.append(row)

        print()
        print("ROW SUMMARY")
        print("-----------")
        print(f"Total rows:           {total_rows}")
        print(f"Rows with timestamp:  {rows_with_timestamp}")

        print()
        print("EVENT TYPES")
        print("-----------")

        for name, count in event_types.most_common():
            print(f"{name}: {count}")

        print()
        print("EVENT SUBTYPES")
        print("--------------")

        for name, count in event_subtypes.most_common(25):
            print(f"{name}: {count}")

        non_numeric = Counter()

        for value, count in glucose_values.items():
            try:
                float(value)
            except ValueError:
                non_numeric[value] += count

        print()
        print("NON-NUMERIC GLUCOSE VALUES")
        print("--------------------------")

        if non_numeric:
            for value, count in non_numeric.most_common():
                print(f"{value}: {count}")
        else:
            print("None")

        print()
        print("FIRST 5 ROW TYPES")
        print("-----------------")

        for i, row in enumerate(samples, start=1):
            print(
                f"{i}. "
                f"Timestamp={row.get('Timestamp')!r} | "
                f"Type={row.get('Event Type')!r} | "
                f"Subtype={row.get('Event Subtype')!r} | "
                f"Glucose={row.get('Glucose Value (mg/dL)')!r}"
            )


if __name__ == "__main__":
    main()
