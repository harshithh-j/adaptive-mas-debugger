from app.graph.workflow import build_debug_graph


def main():
    problem = "The program should calculate the average of a list of numbers."

    code = """def calculate_average(numbers):
    total = 0

    for number in numbers:
        total += number

    return total / len(numbers)


print(calculate_average([]))
"""

    graph = build_debug_graph()

    initial_state = {
        "problem": problem,
        "code": code,
        "analysis": "",
        "bug_report": "",
        "solution": "",
        "verification": "",
        "result": "",
    }

    output = graph.invoke(initial_state)

    print("\n===== CODE ANALYSIS =====\n")
    print(output["analysis"])

    print("\n===== BUG REPORT =====\n")
    print(output["bug_report"])

    print("\n===== PROPOSED SOLUTION =====\n")
    print(output["solution"])

    print("\n===== VERIFICATION =====\n")
    print(output["verification"])


if __name__ == "__main__":
    main()