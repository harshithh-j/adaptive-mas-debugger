from app.graph.workflow import build_debug_graph


def main():

    problem = """
The program processes a list of student records and should return
the student with the highest average score. The program sometimes
returns the wrong student.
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

    graph = build_debug_graph()

    initial_state = initial_state = {
    "problem": problem,
    "code": code,

    "analysis": "",

    # LLM reasoning signals
    "uncertainty": 0.0,
    "ambiguity": 0.0,
    "confidence": 0.0,

    # Code complexity
    "lines_of_code": 0,
    "functions": 0,
    "classes": 0,
    "loops": 0,
    "conditionals": 0,
    "branches": 0,
    "max_nesting_depth": 0,
    "parameters": 0,

    "complexity": 0.0,

    # Adaptive routing
    "escalation_score": 0.0,
    "collaboration_level": "",

    # Multi-agent reasoning
    "bug_report": "",
    "specialist_review": "",
    "solution": "",

    # Execution-based verification
"test_cases": [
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
],

"execution_results": [],
"tests_passed": 0,
"tests_failed": 0,
"execution_status": "",

# Self-correction
"correction_attempts": 0,

# Final verification
"verification": "",
"result": "",

    # Final verification
    "verification": "",
    "result": "",
}

    output = graph.invoke(initial_state)

    print("\n========== ADAPTIVE DEBUGGING RESULT ==========")

    print("\n--- ROUTING ---")
    print("Complexity:", output["complexity"])
    print("Uncertainty:", output["uncertainty"])
    print("Ambiguity:", output["ambiguity"])
    print("Confidence:", output["confidence"])
    print("Escalation Score:", output["escalation_score"])
    print("Collaboration Level:", output["collaboration_level"])

    print("\n--- CODE ANALYSIS ---")
    print(output["analysis"])

    print("\n--- BUG REPORT ---")
    print(output["bug_report"])

    if output["collaboration_level"] == "full":
        print("\n--- SPECIALIST REVIEW ---")
        print(output["specialist_review"])

    print("\n--- GENERATED SOLUTION ---")
    print(output["solution"])

    print("\n--- EXECUTION RESULTS ---")

    for index, result in enumerate(
        output["execution_results"],
        start=1,
    ):
        print(f"\nTest {index}")
        print("Passed:", result["passed"])
        print("Return Code:", result["return_code"])
        print("Timed Out:", result["timed_out"])

        if result["stdout"]:
            print("Output:")
            print(result["stdout"])

        if result["stderr"]:
            print("Error:")
            print(result["stderr"])

    print("\nTests Passed:", output["tests_passed"])
    print("Tests Failed:", output["tests_failed"])
    print("Execution Status:", output["execution_status"])

    print("\n--- FINAL VERIFICATION ---")
    print(output["verification"])

    print("\n==============================================")


if __name__ == "__main__":
    main()