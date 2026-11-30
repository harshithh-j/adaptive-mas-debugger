import pytest

from app.graph.nodes import verifier_node


def create_state(test_cases):
    return {
        "problem": "Fix the add function.",
        "code": "def add(a, b): return a - b",
        "solution": """
EXPLANATION:
Fixed addition.

CODE:
def add(a, b):
    return a + b
""",
        "test_cases": test_cases,
        "correction_attempts": 0,
        "execution_results": [],
        "verification": "",
    }


def test_verifier_all_tests_pass(monkeypatch):

    monkeypatch.setattr(
        "app.graph.nodes.run_assertion_test",
        lambda **kwargs: {
            "passed": True,
            "return_code": 0,
            "stderr": "",
            "timed_out": False,
        },
    )

    monkeypatch.setattr(
        "app.graph.nodes.generate_response",
        lambda prompt: "All tests passed.",
    )

    state = create_state([
        {"test_code": "assert add(2, 3) == 5"}
    ])

    result = verifier_node(state)

    assert result["execution_status"] == "PASSED"
    assert result["tests_passed"] == 1
    assert result["tests_failed"] == 0


def test_verifier_assertion_failure(monkeypatch):

    monkeypatch.setattr(
        "app.graph.nodes.run_assertion_test",
        lambda **kwargs: {
            "passed": False,
            "return_code": 1,
            "stderr": "AssertionError",
            "timed_out": False,
        },
    )

    monkeypatch.setattr(
        "app.graph.nodes.generate_response",
        lambda prompt: "Test failed.",
    )

    state = create_state([
        {"test_code": "assert add(2, 3) == 5"}
    ])

    result = verifier_node(state)

    assert result["execution_status"] == "FAILED"
    assert result["tests_passed"] == 0
    assert result["tests_failed"] == 1
    assert result["correction_attempts"] == 1


def test_verifier_no_test_cases(monkeypatch):

    state = create_state([])

    result = verifier_node(state)

    assert result["execution_status"] == "NOT_VERIFIED"
    assert result["tests_passed"] == 0
    assert result["tests_failed"] == 0
    assert result["correction_attempts"] == 0


def test_verifier_execution_error(monkeypatch):

    monkeypatch.setattr(
        "app.graph.nodes.run_assertion_test",
        lambda **kwargs: {
            "passed": False,
            "return_code": None,
            "stderr": "Execution timed out",
            "timed_out": True,
        },
    )

    monkeypatch.setattr(
        "app.graph.nodes.generate_response",
        lambda prompt: "Execution error.",
    )

    state = create_state([
        {"test_code": "assert add(2, 3) == 5"}
    ])

    result = verifier_node(state)

    assert result["execution_status"] == "ERROR"
    assert result["correction_attempts"] == 1