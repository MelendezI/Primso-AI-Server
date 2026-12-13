"""Restricted read-only research tools."""

from research_catalog import load_catalog


def get_research_overview():

    catalog = load_catalog()

    return {
        "project": catalog["project"],
        "objective": catalog.get("research_objective"),
        "context": catalog.get("research_context"),
        "conclusions": catalog.get("established_conclusions"),
        "status": catalog["status"]
    }


def list_experiments():

    return [
        {
            "id": item["id"],
            "name": item["name"],
            "finding": item["finding"]
        }
        for item in load_catalog()["experiments"]
    ]


def get_experiment(experiment_id):

    for item in load_catalog()["experiments"]:

        if item["id"] == experiment_id:
            return item

    return {"error": "Unknown experiment identifier"}


def get_research_limitations():

    return load_catalog()["limitations"]


def get_research_priorities():

    return load_catalog().get(
        "next_research_priorities", []
    )


FUNCTIONS = {
    "get_research_overview": get_research_overview,
    "list_experiments": list_experiments,
    "get_experiment": get_experiment,
    "get_research_limitations": get_research_limitations,
    "get_research_priorities": get_research_priorities
}


def define_tool(name, description, properties=None):

    properties = properties or {}

    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": {
                "type": "object",
                "properties": properties,
                "required": list(properties),
                "additionalProperties": False
            }
        }
    }


TOOLS = [
    define_tool(
        "get_research_overview",
        "Retrieve Prismo's research objectives and conclusions."
    ),
    define_tool(
        "list_experiments",
        "List available research experiments and findings."
    ),
    define_tool(
        "get_experiment",
        "Retrieve detailed evidence for a research experiment.",
        {
            "experiment_id": {
                "type": "string",
                "description": "Experiment ID such as DD-EXP-006"
            }
        }
    ),
    define_tool(
        "get_research_limitations",
        "Retrieve established research limitations."
    ),
    define_tool(
        "get_research_priorities",
        "Retrieve future research priorities."
    )
]


def execute_tool(name, arguments):

    if name not in FUNCTIONS:
        return {"error": "Tool not permitted"}

    if not isinstance(arguments, dict):
        return {"error": "Invalid arguments"}

    expected = (
        {"experiment_id"}
        if name in ("get_experiment", "list_research_sessions")
        else set()
    )

    if set(arguments) != expected:
        return {"error": "Unexpected arguments"}

    if name in ("get_experiment", "list_research_sessions"):
        if not isinstance(arguments["experiment_id"], str):
            return {"error": "Invalid experiment identifier"}

    return FUNCTIONS[name](**arguments)


def get_metric_definitions():

    import json
    from pathlib import Path

    path = (
        Path(__file__).resolve().parent
        / "knowledge/metric_definitions.json"
    )

    return json.loads(
        path.read_text(encoding="utf-8")
    )


FUNCTIONS["get_metric_definitions"] = get_metric_definitions

TOOLS.append(
    define_tool(
        "get_metric_definitions",
        "Retrieve mathematical metric definitions and "
        "scientific interpretation rules before analyzing "
        "experimental statistics."
    )
)


def list_research_sessions(experiment_id):

    from research_memory import list_sessions

    return list_sessions(
        experiment_id=experiment_id,
        limit=20
    )


FUNCTIONS["list_research_sessions"] = list_research_sessions

TOOLS.append(
    define_tool(
        "list_research_sessions",
        "Discover previous AI research investigations. "
        "Session records are unreviewed interpretations, "
        "not established scientific findings.",
        {
            "experiment_id": {
                "type": "string",
                "description": "Research experiment identifier"
            }
        }
    )
)
