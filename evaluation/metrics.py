COMPONENT_NODES = {
    "code_analyst",
    "bug_finder",
    "specialist",
    "debugger",
    "verifier",
}


def calculate_success(result: dict) -> bool:
    return result.get("execution_status") == "PASSED"


def extract_metrics(case_id: str, mode: str, result: dict) -> dict:

    tests_passed = result.get("tests_passed", 0)
    tests_failed = result.get("tests_failed", 0)

    total_tests = tests_passed + tests_failed

    if total_tests > 0:
        test_pass_rate = tests_passed / total_tests
    else:
        test_pass_rate = 0.0

    nodes_activated = result.get("nodes_activated", [])

    # Count actual component executions, including repeated
    # executions caused by retries.
    activated_components = [
        node
        for node in nodes_activated
        if node in COMPONENT_NODES
    ]

    components_activated = len(activated_components)

    return {
        "case_id": case_id,
        "mode": mode,
        "success": calculate_success(result),
        "tests_passed": tests_passed,
        "tests_failed": tests_failed,
        "test_pass_rate": round(test_pass_rate, 4),
        "collaboration_level": result.get(
            "collaboration_level", ""
        ),
        "escalation_score": result.get(
            "escalation_score", 0.0
        ),
        "correction_attempts": result.get(
            "correction_attempts", 0
        ),
        "components_activated": components_activated,
        "agents_activated": components_activated,
        "component_execution_history": activated_components,
    }