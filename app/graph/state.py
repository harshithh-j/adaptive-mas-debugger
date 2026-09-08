from typing import TypedDict


class DebugState(TypedDict):
    problem: str
    code: str
    analysis: str
    result: str