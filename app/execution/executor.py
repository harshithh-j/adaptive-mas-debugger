import re
import subprocess
import sys
import tempfile
from pathlib import Path


def extract_python_code(solution: str) -> str:
    """
    Extract the Python code from an LLM-generated solution.
    """

    import re

    # First try a fenced Python code block.
    match = re.search(
        r"```python\s*(.*?)```",
        solution,
        re.DOTALL | re.IGNORECASE,
    )

    if match:
        return match.group(1).strip()

    # Then try a generic fenced code block.
    match = re.search(
        r"```\s*(.*?)```",
        solution,
        re.DOTALL,
    )

    if match:
        return match.group(1).strip()

    # If the response contains a CODE: section,
    # extract everything after it.
    if "CODE:" in solution:
        code = solution.split("CODE:", 1)[1]
        return code.strip()

    # Otherwise assume the complete response is code.
    return solution.strip()


def execute_code(
    code: str,
    timeout: int = 5,
) -> dict:
    """
    Execute Python code in a temporary directory.

    Returns execution status, stdout, stderr and
    return code.
    """

    with tempfile.TemporaryDirectory() as temp_dir:

        code_path = Path(temp_dir) / "solution.py"

        code_path.write_text(
            code,
            encoding="utf-8",
        )

        try:
            result = subprocess.run(
                [
                    sys.executable,
                    str(code_path),
                ],
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=temp_dir,
                shell=False,
            )

            return {
                "success": result.returncode == 0,
                "return_code": result.returncode,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "timed_out": False,
            }

        except subprocess.TimeoutExpired as exc:

            return {
                "success": False,
                "return_code": None,
                "stdout": exc.stdout or "",
                "stderr": exc.stderr or "",
                "timed_out": True,
            }

        except Exception as exc:

            return {
                "success": False,
                "return_code": None,
                "stdout": "",
                "stderr": str(exc),
                "timed_out": False,
            }


def run_test_case(
    code: str,
    test_input: str,
    expected_output: str,
    timeout: int = 5,
) -> dict:
    """
    Execute Python code with stdin input and compare
    the resulting stdout against the expected output.
    """

    with tempfile.TemporaryDirectory() as temp_dir:

        code_path = Path(temp_dir) / "solution.py"

        code_path.write_text(
            code,
            encoding="utf-8",
        )

        try:

            result = subprocess.run(
                [
                    sys.executable,
                    str(code_path),
                ],
                input=test_input,
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=temp_dir,
                shell=False,
            )

            actual_output = result.stdout.strip()
            expected = expected_output.strip()

            passed = (
                result.returncode == 0
                and actual_output == expected
            )

            return {
                "passed": passed,
                "actual_output": actual_output,
                "expected_output": expected,
                "stderr": result.stderr,
                "return_code": result.returncode,
                "timed_out": False,
            }

        except subprocess.TimeoutExpired as exc:

            return {
                "passed": False,
                "actual_output": exc.stdout or "",
                "expected_output": expected_output,
                "stderr": exc.stderr or "",
                "return_code": None,
                "timed_out": True,
            }

        except Exception as exc:

            return {
                "passed": False,
                "actual_output": "",
                "expected_output": expected_output,
                "stderr": str(exc),
                "return_code": None,
                "timed_out": False,
            }
        
def run_assertion_test(
    code: str,
    test_code: str,
    timeout: int = 5,
) -> dict:
    """
    Execute the generated program together with a Python
    assertion-based test case.

    The test code is appended to the generated program.
    The test passes if all assertions execute successfully.
    """

    with tempfile.TemporaryDirectory() as temp_dir:

        code_path = Path(temp_dir) / "solution.py"

        combined_code = (
            code
            + "\n\n"
            + "# Test Case\n"
            + test_code
        )

        code_path.write_text(
            combined_code,
            encoding="utf-8",
        )

        try:

            result = subprocess.run(
                [
                    sys.executable,
                    str(code_path),
                ],
                capture_output=True,
                text=True,
                timeout=timeout,
                cwd=temp_dir,
                shell=False,
            )

            passed = result.returncode == 0

            return {
                "passed": passed,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "return_code": result.returncode,
                "timed_out": False,
            }

        except subprocess.TimeoutExpired as exc:

            return {
                "passed": False,
                "stdout": exc.stdout or "",
                "stderr": exc.stderr or "",
                "return_code": None,
                "timed_out": True,
            }

        except Exception as exc:

            return {
                "passed": False,
                "stdout": "",
                "stderr": str(exc),
                "return_code": None,
                "timed_out": False,
            }