from typing import TypedDict


class DebugState(TypedDict):
    problem: str
    code: str
    analysis: str
    bug_report: str
    solution: str
    verification: str
    result: str