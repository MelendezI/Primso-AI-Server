#!/usr/bin/env python3

import json
import os
import urllib.request

from research_tools import TOOLS, execute_tool


MODEL = os.environ.get(
    "PRISMO_MODEL", "llama3.1:8b"
)

URL = "http://127.0.0.1:11434/api/chat"

MAX_ROUNDS = 8


def chat(messages):

    payload = {
        "model": MODEL,
        "stream": False,
        "messages": messages,
        "tools": TOOLS,
        "options": {
            "temperature": 0.1,
            "num_ctx": 8192
        }
    }

    request = urllib.request.Request(
        URL,
        data=json.dumps(payload).encode(),
        headers={
            "Content-Type": "application/json"
        }
    )

    with urllib.request.urlopen(
        request, timeout=300
    ) as response:

        return json.load(response)["message"]


def investigate(question):

    messages = [
        {
            "role": "system",
            "content": (
                "You are Prismo's experimental research assistant. "
                "Retrieve relevant experimental evidence. "
                "Consult get_metric_definitions before interpreting statistics. "
                "Consult get_research_priorities when asked about next steps. "
                "Distinguish established priorities from your own proposals. "
                "Never claim statistical significance without evidence. "
                "Do not invent results. "
                "Distinguish evidence from hypotheses. "
                "Do not provide medical recommendations. "
                "Cite experiment IDs and acknowledge limitations."
            )
        },
        {
            "role": "user",
            "content": question
        }
    ]

    tool_calls = 0

    for step in range(MAX_ROUNDS):

        message = chat(messages)

        messages.append(message)

        calls = message.get("tool_calls", [])

        if not calls:

            print("\n=== AI RESPONSE ===")
            print(message.get("content", ""))
            print(f"\nTool calls executed: {tool_calls}")

            if tool_calls == 0:
                print("WARNING: No research tools were used.")

            return

        for call in calls:

            function = call["function"]

            name = function["name"]
            arguments = function.get("arguments", {})

            print(f"\nAI requested tool: {name}", flush=True)

            result = execute_tool(name, arguments)

            tool_calls += 1

            messages.append({
                "role": "tool",
                "tool_name": name,
                "content": json.dumps(result)
            })

    print("Research stopped: maximum tool rounds reached.")


if __name__ == "__main__":

    print("=" * 65)
    print("PRISMO - AI RESEARCH AGENT")
    print("=" * 65)
    print(f"Model: {MODEL}")

    investigate(
        "Investigate DD-EXP-006. Explain what we discovered "
        "about model agreement, provide quantitative evidence, "
        "and identify the next research priorities."
    )

    print("\nDatabase access: None")
    print("Shell execution: None")
    print("Medical use: Prohibited")
