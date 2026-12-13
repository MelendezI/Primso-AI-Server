#!/usr/bin/env python3

import argparse
import json

from research_memory import (
    list_sessions,
    get_session
)


def main():

    parser = argparse.ArgumentParser(
        description="Prismo research history"
    )

    parser.add_argument(
        "operation",
        choices=["list", "get"]
    )

    parser.add_argument("--experiment")
    parser.add_argument("--session")
    parser.add_argument("--limit", type=int, default=20)

    args = parser.parse_args()

    if args.operation == "list":

        result = list_sessions(
            experiment_id=args.experiment,
            limit=args.limit
        )

    else:

        if not args.session:
            parser.error("Session ID required.")

        result = get_session(args.session)

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
