from typing import TypedDict


class DebugState(TypedDict):
    problem: str
    code: str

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

    # Routing
    complexity: float
    escalation_score: float
    collaboration_level: str

    # Multi-agent reasoning
    bug_report: str
    specialist_review: str
    solution: str
    verification: str
    result: str