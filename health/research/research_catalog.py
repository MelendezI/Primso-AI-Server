#!/usr/bin/env python3

import argparse
import json
from pathlib import Path

CATALOG = (
    Path(__file__).resolve().parent
    / "knowledge/catalog.json"
)


def load_catalog():

    return json.loads(
        CATALOG.read_text(encoding="utf-8")
    )


def main():

    parser = argparse.ArgumentParser(
        description="Prismo research knowledge interface"
    )

    parser.add_argument(
        "operation",
        choices=[
            "overview",
            "experiments",
            "experiment",
            "limitations",
            "principles"
        ]
    )

    parser.add_argument(
        "--id",
        help="Research experiment identifier"
    )

    args = parser.parse_args()

    catalog = load_catalog()

    if args.operation == "overview":

        result = {
            "project": catalog["project"],
            "research_domain": catalog["research_domain"],
            "status": catalog["status"],
            "catalog_version": catalog["catalog_version"],
            "experiment_count": len(catalog["experiments"])
        }

    elif args.operation == "experiments":

        result = catalog["experiments"]

    elif args.operation == "experiment":

        result = next(
            (
                experiment
                for experiment in catalog["experiments"]
                if experiment["id"] == args.id
            ),
            None
        )

        if result is None:
            parser.error("Unknown experiment identifier.")

    elif args.operation == "limitations":

        result = catalog["limitations"]

    else:

        result = catalog["principles"]

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
