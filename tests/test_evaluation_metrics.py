from evaluation.metrics import extract_metrics


def create_result(mode, collaboration_level, nodes):
    return {
        "execution_status": "PASSED",
        "tests_passed": 3,
        "tests_failed": 0,
        "collaboration_level": collaboration_level,
        "escalation_score": 0.2,
        "correction_attempts": 0,
        "nodes_activated": nodes,
    }


def test_single_agent_component_count():
    result = create_result(
        "single",
        "",
        ["debugger", "verifier"],
    )

    metrics = extract_metrics("test_001", "single", result)

    assert metrics["components_activated"] == 2
    assert metrics["agents_activated"] == 2


def test_adaptive_single_component_count():
    result = create_result(
        "adaptive",
        "single",
        ["code_analyst", "adaptive_router", "debugger", "verifier"],
    )

    metrics = extract_metrics("test_002", "adaptive", result)

    assert metrics["components_activated"] == 3


def test_adaptive_limited_component_count():
    result = create_result(
        "adaptive",
        "limited",
        [
            "code_analyst",
            "adaptive_router",
            "bug_finder",
            "debugger",
            "verifier",
        ],
    )

    metrics = extract_metrics("test_003", "adaptive", result)

    assert metrics["components_activated"] == 4


def test_adaptive_full_component_count():
    result = create_result(
        "adaptive",
        "full",
        [
            "code_analyst",
            "adaptive_router",
            "bug_finder",
            "specialist",
            "debugger",
            "verifier",
        ],
    )

    metrics = extract_metrics("test_004", "adaptive", result)

    assert metrics["components_activated"] == 5


def test_fixed_multi_agent_component_count():
    result = create_result(
        "fixed",
        "",
        [
            "code_analyst",
            "bug_finder",
            "specialist",
            "debugger",
            "verifier",
        ],
    )

    metrics = extract_metrics("test_005", "fixed", result)

    assert metrics["components_activated"] == 5


def test_retry_executions_are_counted():
    result = create_result(
        "adaptive",
        "escalated",
        [
            "code_analyst",
            "debugger",
            "verifier",
            "retry_router",
            "specialist",
            "debugger",
            "verifier",
        ],
    )

    metrics = extract_metrics("test_008", "adaptive", result)

    assert metrics["components_activated"] == 6
    assert metrics["component_execution_history"] == [
        "code_analyst",
        "debugger",
        "verifier",
        "specialist",
        "debugger",
        "verifier",
    ]


def test_test_pass_rate():
    result = create_result(
        "single",
        "",
        ["debugger", "verifier"],
    )

    result["tests_passed"] = 2
    result["tests_failed"] = 2

    metrics = extract_metrics("test_006", "single", result)

    assert metrics["test_pass_rate"] == 0.5


def test_success_calculation():
    result = create_result(
        "single",
        "",
        ["debugger", "verifier"],
    )

    metrics = extract_metrics("test_007", "single", result)

    assert metrics["success"] is True