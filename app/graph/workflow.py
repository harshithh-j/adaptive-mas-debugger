from langgraph.graph import StateGraph, START, END

from app.graph.state import DebugState

from app.graph.nodes import (
    code_analyst_node,
    adaptive_router_node,
    bug_finder_node,
    specialist_node,
    debugger_node,
    verifier_node,
)


MAX_CORRECTION_ATTEMPTS = 2


def track_node(name: str, node_function):
    """
    Track every execution of a workflow node.
    Repeated executions during retries are recorded separately.
    """

    def tracked_node(state: DebugState) -> dict:
        result = node_function(state)

        activated_nodes = list(state.get("nodes_activated", []))
        activated_nodes.append(name)

        return {
            **result,
            "nodes_activated": activated_nodes,
        }

    return tracked_node


def route_after_analysis(state: DebugState) -> str:

    level = state["collaboration_level"]

    if level == "single":
        return "single"

    if level == "limited":
        return "limited"

    return "full"


def route_after_bug_finder(state: DebugState) -> str:

    if state["collaboration_level"] == "full":
        return "specialist"

    return "debugger"


def route_after_verification(state: DebugState) -> str:

    if state["execution_status"] == "PASSED":
        return "end"

    if state["execution_status"] == "NOT_VERIFIED":
        return "end"

    if state["correction_attempts"] < MAX_CORRECTION_ATTEMPTS:
        return "retry"

    return "end"


def route_after_retry(state: DebugState) -> str:

    if state["collaboration_level"] == "escalated":
        return "specialist"

    return "debugger"


def retry_router_node(state: DebugState) -> dict:

    if state["collaboration_level"] == "single":
        return {
            "collaboration_level": "escalated"
        }

    return {}


def build_debug_graph():

    graph = StateGraph(DebugState)

    graph.add_node(
        "retry_router",
        track_node("retry_router", retry_router_node),
    )

    graph.add_node(
        "code_analyst",
        track_node("code_analyst", code_analyst_node),
    )

    graph.add_node(
        "adaptive_router",
        track_node("adaptive_router", adaptive_router_node),
    )

    graph.add_node(
        "bug_finder",
        track_node("bug_finder", bug_finder_node),
    )

    graph.add_node(
        "specialist",
        track_node("specialist", specialist_node),
    )

    graph.add_node(
        "debugger",
        track_node("debugger", debugger_node),
    )

    graph.add_node(
        "verifier",
        track_node("verifier", verifier_node),
    )

    graph.add_edge(
        START,
        "code_analyst",
    )

    graph.add_edge(
        "code_analyst",
        "adaptive_router",
    )

    graph.add_conditional_edges(
        "adaptive_router",
        route_after_analysis,
        {
            "single": "debugger",
            "limited": "bug_finder",
            "full": "bug_finder",
        },
    )

    graph.add_conditional_edges(
        "bug_finder",
        route_after_bug_finder,
        {
            "debugger": "debugger",
            "specialist": "specialist",
        },
    )

    graph.add_edge(
        "specialist",
        "debugger",
    )

    graph.add_edge(
        "debugger",
        "verifier",
    )

    graph.add_conditional_edges(
        "verifier",
        route_after_verification,
        {
            "retry": "retry_router",
            "end": END,
        },
    )

    graph.add_conditional_edges(
        "retry_router",
        route_after_retry,
        {
            "specialist": "specialist",
            "debugger": "debugger",
        },
    )

    return graph.compile()