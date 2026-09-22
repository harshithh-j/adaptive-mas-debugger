from langgraph.graph import StateGraph, START, END

from app.graph.state import DebugState
from app.graph.nodes import debugger_node, verifier_node
from app.graph.workflow import route_after_verification


def test_failed_verification_triggers_retry():
    state = {
        "execution_status": "FAILED",
        "correction_attempts": 1,
    }

    result = route_after_verification(state)

    assert result == "retry"


def test_passed_verification_ends():
    state = {
        "execution_status": "PASSED",
        "correction_attempts": 0,
    }

    result = route_after_verification(state)

    assert result == "end"


def test_retry_limit_ends():
    state = {
        "execution_status": "FAILED",
        "correction_attempts": 2,
    }

    result = route_after_verification(state)

    assert result == "end"


def test_actual_retry_flow(monkeypatch):

    def fake_generate_response(prompt):

        if "strict code verification specialist" in prompt:
            return """
The solution passes the execution tests.
The proposed solution should be accepted.
"""

        return """
EXPLANATION:
The addition operation was corrected.

CODE:
def add(a, b):
    return a + b
"""

    monkeypatch.setattr(
        "app.graph.nodes.generate_response",
        fake_generate_response,
    )

    graph = StateGraph(DebugState)

    graph.add_node("verifier", verifier_node)
    graph.add_node("debugger", debugger_node)

    graph.add_edge(START, "verifier")

    graph.add_conditional_edges(
        "verifier",
        route_after_verification,
        {
            "retry": "debugger",
            "end": END,
        },
    )

    graph.add_edge("debugger", "verifier")

    retry_graph = graph.compile()

    initial_state = {
        "problem": "Create a function add(a, b) that returns their sum.",

        "code": """def add(a, b):
    return a - b
""",

        "analysis": (
            "The function may contain an arithmetic error."
        ),

        "uncertainty": 0.5,
        "ambiguity": 0.0,
        "confidence": 0.5,

        "lines_of_code": 2,
        "functions": 1,
        "classes": 0,
        "loops": 0,
        "conditionals": 0,
        "branches": 0,
        "max_nesting_depth": 0,
        "parameters": 2,

        "complexity": 0.1,
        "escalation_score": 0.2,
        "collaboration_level": "single",

        "bug_report": (
            "The function subtracts b from a "
            "instead of adding b."
        ),

        "specialist_review": "",

        "solution": """EXPLANATION:
Incorrect solution.

CODE:
def add(a, b):
    return a - b
""",

        "test_cases": [
            {
                "test_code": """
assert add(2, 3) == 5
"""
            }
        ],

        "execution_results": [],
        "tests_passed": 0,
        "tests_failed": 0,
        "execution_status": "",

        "correction_attempts": 0,

        "verification": "",
        "result": "",
    }

    result = retry_graph.invoke(initial_state)

    assert result["correction_attempts"] == 1
    assert result["tests_passed"] == 1
    assert result["tests_failed"] == 0
    assert result["execution_status"] == "PASSED"