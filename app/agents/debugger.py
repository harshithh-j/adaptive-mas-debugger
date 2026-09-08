from app.models.llm import generate_response


def debug_code(code: str, problem: str) -> str:
    prompt = f"""
You are a software debugging assistant.

Analyze the following programming problem and identify the bug in the code.

Problem:
{problem}

Code:
{code}

Provide:
1. The identified bug
2. Why it occurs
3. A corrected version of the code
4. A brief explanation of the correction
"""

    return generate_response(prompt)