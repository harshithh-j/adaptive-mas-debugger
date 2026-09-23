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

    if mode == "single":
        agents_activated = 2

    elif mode == "fixed":
        agents_activated = 5

    elif result.get("collaboration_level") == "single":
        agents_activated = 2

    elif result.get("collaboration_level") == "limited":
        agents_activated = 4

    elif result.get("collaboration_level") == "full":
        agents_activated = 5

    elif result.get("collaboration_level") == "escalated":
        agents_activated = 5

    else:
        agents_activated = 0

    return {
        "case_id": case_id,
        "mode": mode,
        "success": calculate_success(result),
        "tests_passed": tests_passed,
        "tests_failed": tests_failed,
        "test_pass_rate": round(test_pass_rate, 4),
        "collaboration_level": result.get(
            "collaboration_level",
            "",
        ),
        "escalation_score": result.get(
            "escalation_score",
            0.0,
        ),
        "correction_attempts": result.get(
            "correction_attempts",
            0,
        ),
        "agents_activated": agents_activated,
    }