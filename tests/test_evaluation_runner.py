from evaluation.runner import evaluation_retry_router


def test_passed_verification_ends():
    state = {
        "execution_status": "PASSED",
        "correction_attempts": 0,
    }
    assert evaluation_retry_router(state) == "end"


def test_failed_verification_triggers_retry():
    state = {
        "execution_status": "FAILED",
        "correction_attempts": 0,
    }
    assert evaluation_retry_router(state) == "retry"


def test_execution_error_triggers_retry():
    state = {
        "execution_status": "ERROR",
        "correction_attempts": 1,
    }
    assert evaluation_retry_router(state) == "retry"


def test_retry_limit_ends():
    state = {
        "execution_status": "FAILED",
        "correction_attempts": 2,
    }
    assert evaluation_retry_router(state) == "end"


def test_not_verified_ends_without_retry():
    state = {
        "execution_status": "NOT_VERIFIED",
        "correction_attempts": 0,
    }
    assert evaluation_retry_router(state) == "end"