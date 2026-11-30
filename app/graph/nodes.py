import json
import re

from app.models.llm import generate_response
from app.graph.state import DebugState

from app.analysis.complexity import (
    analyze_code_complexity,
    calculate_complexity_score,
)

from app.execution.executor import (
    extract_python_code,
    run_test_case,
    run_assertion_test,
)


# ============================================================
# Utility Functions
# ============================================================

def _extract_json(text: str) -> dict:
    """
    Extract a JSON object from an LLM response.
    Handles JSON wrapped inside Markdown code fences.
    """

    code_block_match = re.search(
        r"```json\s*(.*?)```",
        text,
        re.DOTALL | re.IGNORECASE,
    )

    if code_block_match:
        json_text = code_block_match.group(1).strip()
        return json.loads(json_text)

    match = re.search(
        r"\{.*\}",
        text,
        re.DOTALL,
    )

    if not match:
        raise ValueError(
            "No JSON object found in LLM response."
        )

    return json.loads(match.group(0))


def _normalize_score(value) -> float:
    """
    Convert a value into a valid score between 0 and 1.
    """

    score = float(value)

    return max(
        0.0,
        min(1.0, score),
    )


# ============================================================
# Code Analysis Node
# ============================================================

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

        analysis = str(
            data["analysis"]
        )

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

    # Objective AST-based complexity analysis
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

        # Raw structural complexity features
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


# ============================================================
# Adaptive Router Node
# ============================================================

def adaptive_router_node(state: DebugState) -> dict:
    """
    Combines objective complexity and LLM-derived reasoning
    signals to determine the required level of collaboration.
    """

    complexity = state["complexity"]
    uncertainty = state["uncertainty"]
    ambiguity = state["ambiguity"]
    confidence = state["confidence"]

    lack_of_confidence = 1.0 - confidence

    # Prototype escalation score.
    #
    # These weights are configurable parameters and will
    # later be validated experimentally.

    escalation_score = (
        0.35 * complexity
        + 0.25 * uncertainty
        + 0.20 * ambiguity
        + 0.20 * lack_of_confidence
    )

    escalation_score = round(
        max(
            0.0,
            min(1.0, escalation_score),
        ),
        4,
    )

    # Prototype routing thresholds:
    #
    # < 0.35  -> Single-agent
    # < 0.65  -> Limited collaboration
    # >= 0.65 -> Full collaboration

    if escalation_score < 0.35:
        collaboration_level = "single"

    elif escalation_score < 0.65:
        collaboration_level = "limited"

    else:
        collaboration_level = "full"

    return {
        "escalation_score": escalation_score,
        "collaboration_level": collaboration_level,
    }

def bug_finder_node(state: DebugState) -> dict:
    """
    Identifies possible bugs and their root causes.
    """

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
4. Alternative possible causes
5. Relevant edge cases

Focus on identifying and reasoning about the problem.

Do not simply assume that the initial analysis is correct.
"""

    bug_report = generate_response(
        prompt
    )

    return {
        "bug_report": bug_report
    }

def specialist_node(state: DebugState) -> dict:
    """
    Provides an independent specialist review.

    This node is activated only when the adaptive router
    selects the FULL collaboration path.
    """

    prompt = f"""
You are a senior software debugging specialist.

Provide an independent review of the debugging problem.

Problem:
{state["problem"]}

Original Code:
{state["code"]}

Initial Analysis:
{state["analysis"]}

Bug Finder Report:
{state["bug_report"]}

Your task is to critically evaluate the previous reasoning.

Do NOT blindly agree with the previous agents.

Determine:

1. Whether the suspected bug is actually plausible
2. Whether there are alternative root causes
3. Which edge cases are important
4. What evidence would confirm or reject the diagnosis
5. What the debugger should consider when creating the fix

Provide a concise technical review.
"""

    specialist_review = generate_response(
        prompt
    )

    return {
        "specialist_review": specialist_review
    }

def debugger_node(state: DebugState) -> dict:
    """
    Generates a corrected Python program.

    Initial attempts use the analysis and agent findings.
    Subsequent attempts use actual execution failures
    and previous verification feedback.
    """

    correction_attempt = state.get(
        "correction_attempts", 0
    )

    previous_execution = state.get(
        "execution_results", []
    )

    previous_verification = state.get(
        "verification", ""
    )

    if correction_attempt == 0:

        correction_context = """
This is the INITIAL debugging attempt.

There is no previous generated solution.

Analyze the original code and agent findings carefully.
Identify the root cause and generate an appropriate fix.

Do not assume that any previous correction has failed.
"""

    else:

        correction_context = f"""
This is correction attempt {correction_attempt}.

The previous generated solution did not pass verification.

Previous execution results:
{previous_execution}

Previous verification analysis:
{previous_verification}

Use the actual execution evidence to identify
what went wrong.

Do not repeat the same mistake.

Generate a new corrected solution.
"""

    prompt = f"""
You are an expert software debugging specialist.

Your task is to generate a corrected Python program.

Problem:
{state["problem"]}

Original Code:
{state["code"]}

Code Analysis:
{state.get("analysis", "")}

Bug Report:
{state.get("bug_report", "")}

Specialist Review:
{state.get("specialist_review", "")}

{correction_context}

IMPORTANT:

1. Preserve the intended functionality.
2. Fix the identified root cause.
3. Consider relevant edge cases.
4. Preserve the original function interfaces.
5. Do not introduce unnecessary behavior.

Return your response using EXACTLY this structure:

EXPLANATION:
<brief explanation>

CODE:
<complete corrected Python program>

The CODE section must contain a complete executable
Python program.

Do not return pseudocode.
Do not omit required imports or functions.
Do not include test code.
"""

    solution = generate_response(prompt)

    return {
        "solution": solution
    }

def verifier_node(state: DebugState) -> dict:
    """
    Verifies the generated solution using assertion-based
    execution tests, followed by LLM interpretation.

    Execution results are authoritative. The LLM cannot
    override the actual execution status.
    """

    test_cases = state.get("test_cases", [])

    # No test cases available
    if not test_cases:
        return {
            "execution_results": [],
            "tests_passed": 0,
            "tests_failed": 0,
            "execution_status": "NOT_VERIFIED",
            "correction_attempts": state.get(
                "correction_attempts", 0
            ),
            "verification": (
                "Verification could not be completed because "
                "no test cases were provided."
            ),
            "result": (
                "NOT_VERIFIED: No test cases were provided."
            ),
        }

    # Extract generated Python code
    try:
        corrected_code = extract_python_code(
            state["solution"]
        )
    except Exception as exc:
        return {
            "execution_results": [],
            "tests_passed": 0,
            "tests_failed": len(test_cases),
            "execution_status": "ERROR",
            "correction_attempts": state.get(
                "correction_attempts", 0
            ),
            "verification": f"Code extraction failed: {exc}",
            "result": "ERROR: Unable to extract generated code.",
        }

    execution_results = []

    tests_passed = 0
    tests_failed = 0
    execution_error = False

    # Execute every assertion-based test
    for test_case in test_cases:

        result = run_assertion_test(
            code=corrected_code,
            test_code=test_case["test_code"],
        )

        execution_results.append(result)

        if result["passed"]:
            tests_passed += 1
        else:
            tests_failed += 1

            # Distinguish execution errors from assertion failures
            if (
                result.get("timed_out", False)
                or result.get("return_code") is None
                or (
                    result.get("return_code", 0) != 0
                    and "AssertionError" not in result.get(
                        "stderr", ""
                    )
                )
            ):
                execution_error = True

    # Determine authoritative execution status
    if execution_error:
        execution_status = "ERROR"

    elif tests_failed > 0:
        execution_status = "FAILED"

    elif tests_passed == len(test_cases):
        execution_status = "PASSED"

    else:
        execution_status = "NOT_VERIFIED"

    correction_attempts = state.get(
        "correction_attempts", 0
    )

    if execution_status in ("FAILED", "ERROR"):
        correction_attempts += 1

    # LLM interpretation of execution evidence
    verification_prompt = f"""
You are a strict code verification specialist.

Evaluate the proposed debugging solution using the
actual execution results.

Problem:
{state["problem"]}

Original Code:
{state["code"]}

Proposed Solution:
{state["solution"]}

Execution Results:
{execution_results}

Tests Passed:
{tests_passed}

Tests Failed:
{tests_failed}

Execution Status:
{execution_status}

Determine:

1. Whether the identified bug is correct.
2. Whether the proposed solution fixes the bug.
3. Whether the execution results support the solution.
4. Whether important bugs or edge cases remain.
5. Whether the solution should be accepted.

IMPORTANT:

The execution status is authoritative.

Do not claim that the solution passed if execution failed.

Do not claim that verification succeeded if execution
status is NOT_VERIFIED or ERROR.

Base your conclusion on the actual execution evidence.
"""

    try:
        verification = generate_response(
            verification_prompt
        )
    except Exception as exc:
        verification = (
            f"LLM verification analysis unavailable: {exc}"
        )

    # Ensure the final result cannot contradict execution
    result_summary = (
        f"Execution Status: {execution_status}\n"
        f"Tests Passed: {tests_passed}\n"
        f"Tests Failed: {tests_failed}\n\n"
        f"{verification}"
    )

    return {
        "execution_results": execution_results,
        "tests_passed": tests_passed,
        "tests_failed": tests_failed,
        "execution_status": execution_status,
        "correction_attempts": correction_attempts,
        "verification": verification,
        "result": result_summary,
    }