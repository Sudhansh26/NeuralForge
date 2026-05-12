from langgraph.graph import (
    StateGraph,
    END
)

from backend.graph.state import GraphState

from backend.agents.planner import planner_node
from backend.agents.coder import coder_node
from backend.agents.validator import validator_node
from backend.agents.fixer import fixer_node


MAX_FIX_ATTEMPTS = 1

workflow = StateGraph(GraphState)

workflow.add_node(
    "planner",
    planner_node
)

workflow.add_node(
    "coder",
    coder_node
)

workflow.add_node(
    "validator",
    validator_node
)

workflow.add_node(
    "fixer",
    fixer_node
)

workflow.set_entry_point(
    "planner"
)

workflow.add_edge(
    "planner",
    "coder"
)

workflow.add_edge(
    "coder",
    "validator"
)


def route_validation(state):

    if state["error"] != "" and state.get("fix_attempts", 0) < MAX_FIX_ATTEMPTS:
        return "fixer"

    return END


workflow.add_conditional_edges(
    "validator",
    route_validation
)

workflow.add_edge(
    "fixer",
    "validator"
)

app_graph = workflow.compile()
