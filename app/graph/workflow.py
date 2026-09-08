from langgraph.graph import StateGraph, START, END

from app.graph.state import DebugState
from app.graph.nodes import (
    code_analyst_node,
    bug_finder_node,
    debugger_node,
    verifier_node,
)


def build_debug_graph():
    graph = StateGraph(DebugState)

    graph.add_node("code_analyst", code_analyst_node)
    graph.add_node("bug_finder", bug_finder_node)
    graph.add_node("debugger", debugger_node)
    graph.add_node("verifier", verifier_node)

    graph.add_edge(START, "code_analyst")
    graph.add_edge("code_analyst", "bug_finder")
    graph.add_edge("bug_finder", "debugger")
    graph.add_edge("debugger", "verifier")
    graph.add_edge("verifier", END)

    return graph.compile()