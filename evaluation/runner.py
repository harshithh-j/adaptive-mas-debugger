from langgraph.graph import StateGraph, START, END

from app.models.llm import reset_llm_metrics, get_llm_metrics
from app.graph.state import DebugState

from app.graph.nodes import (
    code_analyst_node,
    bug_finder_node,
    specialist_node,
    debugger_node,
    verifier_node,
)

from app.graph.workflow import build_debug_graph, track_node

from evaluation.metrics import extract_metrics


MAX_CORRECTION_ATTEMPTS = 2


def build_initial_state(case: dict) -> dict:
    return {
        "problem": case["problem"],
        "code": case["code"],
        "test_cases": case["test_cases"],

        "analysis": "",

        "uncertainty": 0.0,
        "ambiguity": 0.0,
        "confidence": 0.0,

        "lines_of_code": 0,
        "functions": 0,
        "classes": 0,
        "loops": 0,
        "conditionals": 0,
        "branches": 0,
        "max_nesting_depth": 0,
        "parameters": 0,

        "complexity": 0.0,
        "escalation_score": 0.0,
        "collaboration_level": "",

        "bug_report": "",
        "specialist_review": "",
        "solution": "",

        "execution_results": [],
        "tests_passed": 0,
        "tests_failed": 0,
        "execution_status": "",

        "correction_attempts": 0,

        "nodes_activated": [],

        "verification": "",
        "result": "",
    }


def run_adaptive_case(case: dict) -> dict:
    reset_llm_metrics()

    graph = build_debug_graph()

    initial_state = build_initial_state(case)

    result = graph.invoke(initial_state)

    llm_metrics = get_llm_metrics()

    metrics = extract_metrics(
        case_id=case["id"],
        mode="adaptive",
        result=result,
    )

    metrics.update(llm_metrics)

    return metrics


def evaluation_retry_router(state: DebugState) -> str:

    execution_status = state.get("execution_status", "")

    if execution_status == "PASSED":
        return "end"

    if execution_status == "NOT_VERIFIED":
        return "end"

    if execution_status in ("FAILED", "ERROR"):

        if (
            state.get("correction_attempts", 0)
            < MAX_CORRECTION_ATTEMPTS
        ):
            return "retry"

    return "end"


def run_single_case(case: dict) -> dict:
    reset_llm_metrics()

    graph = StateGraph(DebugState)

    graph.add_node(
        "debugger",
        track_node("debugger", debugger_node),
    )

    graph.add_node(
        "verifier",
        track_node("verifier", verifier_node),
    )

    graph.add_edge(START, "debugger")
    graph.add_edge("debugger", "verifier")

    graph.add_conditional_edges(
        "verifier",
        evaluation_retry_router,
        {
            "retry": "debugger",
            "end": END,
        },
    )

    initial_state = build_initial_state(case)

    compiled_graph = graph.compile()

    result = compiled_graph.invoke(initial_state)

    llm_metrics = get_llm_metrics()

    metrics = extract_metrics(
        case_id=case["id"],
        mode="single",
        result=result,
    )

    metrics.update(llm_metrics)

    return metrics


def run_fixed_case(case: dict) -> dict:
    reset_llm_metrics()

    graph = StateGraph(DebugState)

    graph.add_node(
        "code_analyst",
        track_node("code_analyst", code_analyst_node),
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

    # Fixed multi-agent workflow
    graph.add_edge(START, "code_analyst")
    graph.add_edge("code_analyst", "bug_finder")
    graph.add_edge("bug_finder", "specialist")
    graph.add_edge("specialist", "debugger")
    graph.add_edge("debugger", "verifier")

    # Restart the complete fixed workflow on retry
    graph.add_conditional_edges(
        "verifier",
        evaluation_retry_router,
        {
            "retry": "code_analyst",
            "end": END,
        },
    )

    initial_state = build_initial_state(case)

    compiled_graph = graph.compile()

    result = compiled_graph.invoke(initial_state)

    llm_metrics = get_llm_metrics()

    metrics = extract_metrics(
        case_id=case["id"],
        mode="fixed",
        result=result,
    )

    metrics.update(llm_metrics)

    return metrics