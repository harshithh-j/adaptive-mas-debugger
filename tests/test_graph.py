from app.graph.workflow import build_debug_graph


def test_adaptive_debug_graph():

    graph = build_debug_graph()

    state = {
    "problem": """
    The program crashes when dividing by zero.
    """,

    "code": """def divide(a, b):
    return a / b
""",

    "test_cases": [
        {
            "test_code": """
result = divide(10, 2)
assert result == 5
"""
        }
    ],

    "analysis": "",

    "complexity": 0.0,
    "uncertainty": 0.0,
    "ambiguity": 0.0,
    "confidence": 0.0,

    "escalation_score": 0.0,
    "collaboration_level": "",

    "bug_report": "",
    "specialist_review": "",
    "solution": "",
    "verification": "",
    "result": "",
}
    output = graph.invoke(state)

    assert output["analysis"]
    assert 0.0 <= output["complexity"] <= 1.0
    assert 0.0 <= output["uncertainty"] <= 1.0
    assert 0.0 <= output["ambiguity"] <= 1.0
    assert 0.0 <= output["confidence"] <= 1.0

    assert 0.0 <= output["escalation_score"] <= 1.0

    assert output["collaboration_level"] in {
        "single",
        "limited",
        "full",
    }

    assert output["solution"]
    assert output["verification"]