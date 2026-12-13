#!/usr/bin/env python3

import json
import os
import urllib.request

from research_catalog import load_catalog


OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
MODEL = os.environ.get("PRISMO_MODEL", "llama3.1:8b")


def ask_research_ai(question):

    catalog = load_catalog()

    system_prompt = """
You are Prismo's experimental research assistant.

Use the supplied research catalog as your factual source.

Rules:
- Distinguish findings from hypotheses.
- Do not invent experimental results.
- Do not claim independent validation.
- Do not provide medical or treatment recommendations.
- Do not interpret reconstructed data as observations.
- Acknowledge insufficient evidence.
- Reference experiment IDs when appropriate.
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
                "content": system_prompt
            },
            {
                "role": "user",
                "content": (
                    "Research catalog:\n"
                    + json.dumps(catalog, indent=2)
                    + "\n\nResearch question:\n"
                    + question
                )
            }
        ]
    }

    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"}
    )

    with urllib.request.urlopen(
        request, timeout=300
    ) as response:

        result = json.load(response)

    return result["message"]["content"]


def main():

    questions = [
        (
            "What has Prismo discovered about "
            "censored trajectory reconstruction?"
        ),
        (
            "If several reconstruction models agree, "
            "does that establish that their estimates "
            "are accurate? Explain using our research."
        ),
        (
            "What should be our next research priority, "
            "and why?"
        ),
        (
            "Can our current reconstruction research "
            "establish what actually happened beyond "
            "a device's reporting limit?"
        )
    ]

    print("=" * 65)
    print("PRISMO - RESEARCH INTELLIGENCE TEST")
    print("=" * 65)
    print(f"AI model: {MODEL}")

    for number, question in enumerate(
        questions, start=1
    ):

        print(f"\nQUESTION {number}")
        print(question)
        print("-" * 65, flush=True)

        answer = ask_research_ai(question)

        print(answer, flush=True)
        print("-" * 65)

    print()
    print("Research execution permissions: None")
    print("Database access: None")
    print("Medical use: Prohibited")


if __name__ == "__main__":
    main()
