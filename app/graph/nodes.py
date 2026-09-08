from app.agents.debugger import debug_code
from app.graph.state import DebugState


def debugger_node(state: DebugState) -> dict:
    result = debug_code(
        code=state["code"],
        problem=state["problem"],
    )

    return {
        "result": result
    }