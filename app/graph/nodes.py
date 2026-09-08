from app.agents.debugger import debug_code
from app.models.llm import generate_response
from app.graph.state import DebugState


def code_analyst_node(state: DebugState) -> dict:
    prompt = f"""
You are a code analysis specialist.

Analyze the following programming problem and code.

Problem:
{state["problem"]}

Code:
{state["code"]}

Explain:
1. What the code is intended to do
2. How the code works
3. Important functions, variables, and control flow
4. Any suspicious areas that may contain bugs

Do not propose a final fix yet.
"""

    analysis = generate_response(prompt)

    return {
        "analysis": analysis
    }


def bug_finder_node(state: DebugState) -> dict:
    prompt = f"""
You are a bug detection specialist.

Identify the likely bugs and root causes in the following code.

Problem:
{state["problem"]}

Code:
{state["code"]}

Previous code analysis:
{state["analysis"]}

Provide:
1. The suspected bug
2. The root cause
3. Why the bug occurs
4. Any relevant edge cases

Focus on finding the problem rather than rewriting the entire solution.
"""

    bug_report = generate_response(prompt)

    return {
        "bug_report": bug_report
    }


def debugger_node(state: DebugState) -> dict:
    prompt = f"""
You are a software debugging specialist.

Develop a concrete correction for the identified bug.

Problem:
{state["problem"]}

Code:
{state["code"]}

Code analysis:
{state["analysis"]}

Bug report:
{state["bug_report"]}

Provide:
1. The corrected code
2. An explanation of the correction
3. Why the correction solves the identified bug
"""

    solution = generate_response(prompt)

    return {
        "solution": solution
    }


def verifier_node(state: DebugState) -> dict:
    prompt = f"""
You are a strict code verification specialist.

Critically evaluate the proposed debugging solution.

Problem:
{state["problem"]}

Original code:
{state["code"]}

Bug report:
{state["bug_report"]}

Proposed solution:
{state["solution"]}

Determine:
1. Whether the identified bug is correct
2. Whether the proposed solution actually fixes it
3. Whether there are remaining bugs or edge cases
4. Whether the solution should be accepted

Give a clear final verdict.
"""

    verification = generate_response(prompt)

    return {
        "verification": verification,
        "result": verification
    }