from app.graph.workflow import build_debug_graph


def test_self_correction_loop():

    problem = """
    The program processes a list of student records and should return
    the student with the highest average score.
    """

    code = """def highest_student(students):
    highest = None
    highest_average = 0

    for student in students:
        average = sum(student["scores"]) / len(student["scores"])

        if average > highest_average:
            highest_average = average
            highest = student

    return highest
"""

    test_cases = [
        {
            "test_code": """
students = [
    {"name": "Alice", "scores": [80, 90, 70]},
    {"name": "Bob", "scores": [95, 85, 90]},
    {"name": "Charlie", "scores": [60, 100, 80]},
]

result = highest_student(students)

assert result["name"] == "Bob"
"""
        },
        {
            "test_code": """
students = [
    {"name": "Alice", "scores": [100, 100]},
    {"name": "Bob", "scores": [50, 60]},
]

result = highest_student(students)

assert result["name"] == "Alice"
"""
        },
    ]

    graph = build_debug_graph()

    initial_state = {
        "problem": problem,
        "code": code,

        "analysis": "",

        "lines_of_code": 0,
        "functions": 0,
        "classes": 0,
        "loops": 0,
        "conditionals": 0,
        "branches": 0,
        "max_nesting_depth": 0,
        "parameters": 0,

        "complexity": 0.0,
        "uncertainty": 0.0,
        "ambiguity": 0.0,
        "confidence": 0.0,

        "escalation_score": 0.0,
        "collaboration_level": "",

        "bug_report": "",
        "specialist_review": "",
        "solution": "",

        "test_cases": test_cases,

        "execution_results": [],
        "tests_passed": 0,
        "tests_failed": 0,
        "execution_status": "",

        "correction_attempts": 0,

        "verification": "",
        "result": "",
    }

    output = graph.invoke(initial_state)

    print("\n========== SELF-CORRECTION TEST ==========")

    print(
        "Correction attempts:",
        output["correction_attempts"],
    )

    print(
        "Tests passed:",
        output["tests_passed"],
    )

    print(
        "Tests failed:",
        output["tests_failed"],
    )

    print(
        "Execution status:",
        output["execution_status"],
    )

    print("\nFinal solution:")
    print(output["solution"])

    print("\nFinal verification:")
    print(output["verification"])

    print("==========================================")

    assert output["correction_attempts"] <= 2