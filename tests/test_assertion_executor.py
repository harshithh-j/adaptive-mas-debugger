from app.execution.executor import run_assertion_test


def test_assertion_passes():

    code = """
def add(a, b):
    return a + b
"""

    test_code = """
result = add(2, 3)
assert result == 5
"""

    result = run_assertion_test(
        code=code,
        test_code=test_code,
    )

    assert result["passed"] is True


def test_assertion_fails():

    code = """
def add(a, b):
    return a + b
"""

    test_code = """
result = add(2, 3)
assert result == 10
"""

    result = run_assertion_test(
        code=code,
        test_code=test_code,
    )

    assert result["passed"] is False