#!/usr/bin/env python3

import json
from research_memory import save_session
import os
import urllib.request

from research_controller import prepare_experiment_review


MODEL = os.environ.get(
    "PRISMO_MODEL", "llama3.1:8b"
)

URL = "http://127.0.0.1:11434/api/chat"


def review(package):

    prompt = """
You are Prismo's experimental research assistant.

Analyze the supplied evidence.

Requirements:
1. Explain the experiment's findings.
2. Interpret metrics using supplied definitions.
3. Report established priorities accurately.
4. Separate new hypotheses from established findings.
5. Do not invent tool calls or results.
6. Do not claim statistical significance.
7. Do not provide medical recommendations.

Candidate coverage measures reference observations
inside candidate prediction boundaries.
It does not measure agreement or possible solutions.
"""

    payload = {
        "model": MODEL,
        "stream": False,
        "options": {
            "temperature": 0.1,
            "num_ctx": 8192
        },
        "messages": [
            {
                "role": "system",
                "content": prompt
            },
            {
                "role": "user",
                "content": json.dumps(package, indent=2)
            }
        ]
    }

    request = urllib.request.Request(
        URL,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"}
    )

    with urllib.request.urlopen(
        request, timeout=300
    ) as response:

        return json.load(response)["message"]["content"]


def main():

    package = prepare_experiment_review("DD-EXP-006")

    print("=" * 65)
    print("PRISMO - CONTROLLED RESEARCH REVIEW")
    print("=" * 65)
    print(f"Model: {MODEL}")

    print("\nVERIFIED TOOL EXECUTION")

    for item in package["execution_log"]:
        print(f"[PASS] {item['tool']}")

    print("\nAI INTERPRETATION")
    print("-" * 65, flush=True)

    interpretation = review(package)

    print(interpretation)

    destination = save_session(
        MODEL,
        package,
        interpretation
    )

    print(f"\nResearch session saved: {destination}")

    print("\nDatabase access: None")
    print("Shell execution: None")
    print("Medical use: Prohibited")


if __name__ == "__main__":
    main()
