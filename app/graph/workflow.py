from langgraph.graph import StateGraph, START, END

from app.graph.state import DebugState
from app.graph.nodes import debugger_node


def build_debug_graph():
    graph = StateGraph(DebugState)

    graph.add_node("debugger", debugger_node)

    graph.add_edge(START, "debugger")
    graph.add_edge("debugger", END)

    return graph.compile()