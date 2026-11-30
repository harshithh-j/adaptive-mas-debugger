from typing import TypedDict


class DebugState(TypedDict):
    # Input
    problem: str
    code: str

    # Initial LLM analysis
    analysis: str

    # LLM-derived reasoning signals
    uncertainty: float
    ambiguity: float
    confidence: float

    # Objective code-complexity features
    lines_of_code: int
    functions: int
    classes: int
    loops: int
    conditionals: int
    branches: int
    max_nesting_depth: int
    parameters: int

    # Adaptive routing
    complexity: float
    escalation_score: float
    collaboration_level: str

    # Multi-agent reasoning
    bug_report: str
    specialist_review: str
    solution: str

    # Execution-based verification
    test_cases: list
    execution_results: list
    tests_passed: int
    tests_failed: int
    execution_status: str

    # Self-correction
    correction_attempts: int

    # Actual workflow execution tracking
    nodes_activated: list

    # Final verification
    verification: str
    result: str