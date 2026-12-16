#!/usr/bin/env python3

"""Prismo read-only scientific knowledge MCP server."""

import json
from pathlib import Path

from mcp.server.fastmcp import FastMCP


SERVER = FastMCP("prismo-knowledge")

KNOWLEDGE = (
    Path(__file__).resolve().parent.parent
    / "research/knowledge"
)


@SERVER.tool()
def get_scientific_definitions() -> dict:
    """Retrieve scientific metric definitions and interpretation rules."""

    return json.loads(
        (KNOWLEDGE / "metric_definitions.json").read_text(
            encoding="utf-8"
        )
    )


@SERVER.tool()
def get_research_principles() -> dict:
    """Retrieve Prismo's established research integrity principles."""

    return {
        "project": "Prismo Research Intelligence",
        "principles": [
            "Recorded observations must remain unchanged.",
            "Calculated and reconstructed information must remain separate.",
            "Model agreement does not establish confidence.",
            "Hypotheses must be distinguished from established findings.",
            "Independent validation is required.",
            "AI interpretations are not verified scientific findings.",
            "Reconstructed glucose information must not guide medical decisions."
        ],
        "medical_use": False
    }


@SERVER.tool()
def get_available_capabilities() -> dict:
    """Describe Prismo's currently developed research capabilities."""

    return {
        "implementation_id": "PRISMO-MCP-001",
        "capabilities": [
            "Deterministic mathematical computation",
            "Experimental trajectory reconstruction",
            "Automated parameter optimization",
            "Ensemble model evaluation",
            "Scientific metric interpretation",
            "Persistent research session storage"
        ],
        "exposed_access": "general scientific knowledge only",
        "database_access": False,
        "shell_execution": False,
        "private_research_access": False,
        "medical_device_control": False
    }


if __name__ == "__main__":
    SERVER.run(transport="stdio")
