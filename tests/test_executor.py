from app.execution.executor import (
    execute_code,
    run_test_case,
)


def test_successful_execution():

    code = """
print(2 + 3)
"""

    result = execute_code(code)

    assert result["success"] is True
    assert "5" in result["stdout"]


def test_failed_execution():

    code = """
print(undefined_variable)
"""

    result = execute_code(code)

    assert result["success"] is False
    assert result["return_code"] != 0
    assert "NameError" in result["stderr"]


def test_timeout():

    code = """
while True:
    pass
"""

    result = execute_code(
        code,
        timeout=1,
    )

    assert result["success"] is False
    assert result["timed_out"] is True


def test_test_case_passes():

    code = """
a = int(input())
b = int(input())

print(a + b)
"""

    result = run_test_case(
        code=code,
        test_input="2\n3\n",
        expected_output="5",
    )

    assert result["passed"] is True


def test_test_case_fails():

    code = """
a = int(input())
b = int(input())

print(a - b)
"""

    result = run_test_case(
        code=code,
        test_input="2\n3\n",
        expected_output="5",
    )

    assert result["passed"] is False