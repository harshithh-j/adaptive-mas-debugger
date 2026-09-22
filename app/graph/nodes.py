import json
import re

from app.models.llm import generate_response
from app.graph.state import DebugState

from app.analysis.complexity import (
    analyze_code_complexity,
    calculate_complexity_score,
)

def _extract_json(text: str) -> dict:
    """
    Extract a JSON object from the LLM response.

    The model may return plain JSON or JSON inside
    a markdown code block.
    """

    # First try to find a JSON object directly.
    match = re.search(r"\{.*\}", text, re.DOTALL)

    if not match:
        raise ValueError("No JSON object found in LLM response.")

    json_text = match.group(0)

    return json.loads(json_text)


def _normalize_score(value) -> float:
    """
    Convert a signal into a valid [0, 1] float.
    """

    try:
        score = float(value)
    except (TypeError, ValueError):
        raise ValueError(f"Invalid score: {value}")

    return max(0.0, min(1.0, score))


def code_analyst_node(state: DebugState) -> dict:
    """
    Performs the initial LLM analysis and produces
    reasoning-related signals.

    Code complexity is calculated separately using
    objective AST-based features.
    """

    prompt = f"""
You are the initial analysis component of an adaptive
automated code debugging system.

Analyze the programming problem and code below.

Problem:
{state["problem"]}

Code:
{state["code"]}

Your task has TWO parts.

PART 1:
Provide a concise technical analysis of the code and
the likely debugging situation.

PART 2:
Estimate THREE diagnostic signals related to the
reasoning uncertainty of the problem.

Return ONLY valid JSON in exactly this structure:

{{
    "analysis": "concise technical analysis",
    "uncertainty": 0.0,
    "ambiguity": 0.0,
    "confidence": 0.0
}}

All three scores MUST be numbers between 0 and 1.

Score definitions:

uncertainty:
0.0 = root cause is very clear
1.0 = root cause is highly uncertain

ambiguity:
0.0 = problem has one clear interpretation or cause
1.0 = multiple plausible interpretations or causes

confidence:
0.0 = very low confidence in the initial diagnosis
1.0 = very high confidence in the initial diagnosis

Important:
Do not calculate code complexity.
Do not decide the collaboration level.
Do not output "easy", "medium", or "hard".
Only provide the analysis and the three numerical
reasoning signals.
"""

    raw_response = generate_response(prompt)
    print("\n========== RAW ANALYSIS RESPONSE ==========")
    print(raw_response)
    print("============================================\n")

    try:
        data = _extract_json(raw_response)

        analysis = str(data["analysis"])

        uncertainty = _normalize_score(
            data["uncertainty"]
        )

        ambiguity = _normalize_score(
            data["ambiguity"]
        )

        confidence = _normalize_score(
            data["confidence"]
        )

    except (
        ValueError,
        KeyError,
        json.JSONDecodeError,
        TypeError,
    ) as exc:

        analysis = raw_response

        uncertainty = 0.5
        ambiguity = 0.5
        confidence = 0.5

        print(
            f"\nWarning: structured signal extraction failed: {exc}"
        )

        print(
            "Using neutral reasoning signals."
        )

    # Objective code-complexity analysis
    complexity_features = analyze_code_complexity(
        state["code"]
    )

    complexity = calculate_complexity_score(
        complexity_features
    )

    return {
        "analysis": analysis,

        # LLM-derived reasoning signals
        "uncertainty": uncertainty,
        "ambiguity": ambiguity,
        "confidence": confidence,

        # Objective complexity score
        "complexity": complexity,

        # Raw complexity features
        "lines_of_code": complexity_features[
            "lines_of_code"
        ],
        "functions": complexity_features[
            "functions"
        ],
        "classes": complexity_features[
            "classes"
        ],
        "loops": complexity_features[
            "loops"
        ],
        "conditionals": complexity_features[
            "conditionals"
        ],
        "branches": complexity_features[
            "branches"
        ],
        "max_nesting_depth": complexity_features[
            "max_nesting_depth"
        ],
        "parameters": complexity_features[
            "parameters"
        ],
    }


def adaptive_router_node(state: DebugState) -> dict:
    """
    Convert the initial diagnostic signals into an
    escalation score and collaboration level.

    This is deterministic Python logic, not an LLM call.
    """

    complexity = state["complexity"]
    uncertainty = state["uncertainty"]
    ambiguity = state["ambiguity"]
    confidence = state["confidence"]

    # Lack of confidence contributes positively to escalation.
    lack_of_confidence = 1.0 - confidence

    # Initial research configuration.
    escalation_score = (
        0.35 * complexity
        + 0.25 * uncertainty
        + 0.20 * ambiguity
        + 0.20 * lack_of_confidence
    )

    # Initial configurable thresholds.
    #
    # These are prototype thresholds, not claimed as optimal.
    if escalation_score < 0.35:
        collaboration_level = "single"

    elif escalation_score < 0.65:
        collaboration_level = "limited"

    else:
        collaboration_level = "full"

    return {
        "escalation_score": round(escalation_score, 4),
        "collaboration_level": collaboration_level,
    }


def debugger_node(state: DebugState) -> dict:

    prompt = f"""
You are a software debugging specialist.

Solve the following programming problem.

Problem:
{state["problem"]}

Code:
{state["code"]}

Initial analysis:
{state["analysis"]}

Bug Finder report:
{state["bug_report"]}

Independent specialist review:
{state["specialist_review"]}

Use the available evidence to determine the most likely
root cause.

Provide:

1. The identified bug
2. The root cause
3. The corrected code
4. Why the correction solves the problem
5. Important edge cases
"""

    solution = generate_response(prompt)

    return {
        "solution": solution
    }

def bug_finder_node(state: DebugState) -> dict:
    """
    Additional specialist activated when the router
    determines that collaboration is necessary.
    """

    prompt = f"""
You are a bug detection specialist in a multi-agent
software debugging system.

Independently investigate the possible bug.

Problem:
{state["problem"]}

Code:
{state["code"]}

Initial analysis:
{state["analysis"]}

Identify:

1. The most likely bug
2. Its root cause
3. Alternative possible causes
4. Relevant edge cases
5. Any concerns with the initial analysis

Do not simply agree with the initial analysis.
Critically evaluate it.
"""

    bug_report = generate_response(prompt)

    return {
        "bug_report": bug_report
    }


def verifier_node(state: DebugState) -> dict:
    """
    Final verification agent.

    Verification is common to all collaboration levels.
    """

    prompt = f"""
You are a strict code verification specialist.

Evaluate the proposed debugging solution.

Problem:
{state["problem"]}

Original code:
{state["code"]}

Initial analysis:
{state["analysis"]}

Bug report:
{state["bug_report"]}

Proposed solution:
{state["solution"]}

Determine:

1. Whether the identified bug is correct
2. Whether the proposed solution fixes it
3. Whether important edge cases remain
4. Whether the solution should be accepted
5. Any corrections that are still necessary

Give a clear final verdict.
"""

    verification = generate_response(prompt)

    return {
        "verification": verification,
        "result": verification,
    }



def specialist_node(state: DebugState) -> dict:
    """
    Additional specialist used only for high-escalation
    debugging problems.
    """

    prompt = f"""
You are an independent senior debugging specialist.

Perform a second, independent investigation of this
debugging problem.

Problem:
{state["problem"]}

Code:
{state["code"]}

Initial analysis:
{state["analysis"]}

Bug Finder report:
{state["bug_report"]}

Do not blindly agree with the other agents.

Determine:

1. Whether the suspected root cause is correct
2. Whether another root cause is possible
3. Whether the proposed debugging direction is sound
4. What the final debugger should pay special attention to

Provide a concise technical assessment.
"""

    specialist_review = generate_response(prompt)

    return {
        "specialist_review": specialist_review
    }