"""Controlled research evidence retrieval."""

from research_tools import execute_tool


def prepare_experiment_review(experiment_id):

    requests = [
        (
            "experiment_evidence",
            "get_experiment",
            {"experiment_id": experiment_id}
        ),
        (
            "scientific_definitions",
            "get_metric_definitions",
            {}
        ),
        (
            "research_limitations",
            "get_research_limitations",
            {}
        ),
        (
            "established_priorities",
            "get_research_priorities",
            {}
        )
    ]

    evidence = {}
    execution_log = []

    for key, tool, arguments in requests:

        result = execute_tool(tool, arguments)

        if isinstance(result, dict) and "error" in result:
            raise RuntimeError(
                f"Research tool failed: {tool}"
            )

        evidence[key] = result

        execution_log.append({
            "tool": tool,
            "status": "completed",
            "requested_by": "research_controller"
        })

    return {
        "workflow": "experiment_review",
        "experiment_id": experiment_id,
        "evidence": evidence,
        "execution_log": execution_log,
        "status": "experimental",
        "medical_use": False
    }
