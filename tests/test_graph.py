from app.graph.workflow import build_debug_graph


def test_debug_graph():
    graph = build_debug_graph()

    state = {
    "problem": "The program crashes when dividing by zero.",
    "code": """def divide(a, b):
    return a / b

print(divide(10, 0))
""",
    "analysis": "",
    "bug_report": "",
    "solution": "",
    "verification": "",
    "result": "",
}

    output = graph.invoke(state)

    assert "result" in output
    assert len(output["result"]) > 0