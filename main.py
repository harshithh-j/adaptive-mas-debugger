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


students = [
    {"name": "Alice", "scores": [80, 90, 70]},
    {"name": "Bob", "scores": [95, 85, 90]},
    {"name": "Charlie", "scores": [60, 100, 80]}
]

print(highest_student(students))
"""

    graph = build_debug_graph()

    initial_state = {
        "problem": problem,
        "code": code,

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

    output = graph.invoke(initial_state)

    print("\n==============================")
    print("INITIAL ANALYSIS")
    print("==============================\n")
    print(output["analysis"])

    print("\n==============================")
    print("ROUTING SIGNALS")
    print("==============================\n")

    print(f"Complexity:   {output['complexity']:.2f}")
    print(f"Uncertainty:  {output['uncertainty']:.2f}")
    print(f"Ambiguity:    {output['ambiguity']:.2f}")
    print(f"Confidence:   {output['confidence']:.2f}")

    print(
        f"\nEscalation Score: "
        f"{output['escalation_score']:.2f}"
    )

    print(
        f"Collaboration Level: "
        f"{output['collaboration_level'].upper()}"
    )

    if output["bug_report"]:
        print("\n==============================")
        print("BUG FINDER")
        print("==============================\n")
        print(output["bug_report"])

    if output["specialist_review"]:
        print("\n==============================")
        print("SPECIALIST REVIEW")
        print("==============================\n")
        print(output["specialist_review"])

    print("\n==============================")
    print("PROPOSED SOLUTION")
    print("==============================\n")
    print(output["solution"])

    print("\n==============================")
    print("VERIFICATION")
    print("==============================\n")
    print(output["verification"])


if __name__ == "__main__":
    main()