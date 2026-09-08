from app.agents.debugger import debug_code


def test_debug_code_returns_response():
    problem = "Find the bug in this code."

    code = """def divide(a, b):
    return a / b

print(divide(10, 0))
"""

    result = debug_code(code, problem)

    assert result is not None
    assert len(result) > 0