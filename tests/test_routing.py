from app.graph.workflow import build_debug_graph


def run_case(name, problem, code):
    graph = build_debug_graph()

    initial_state = {
        "problem": problem,
        "code": code,

        "analysis": "",

        "uncertainty": 0.0,
        "ambiguity": 0.0,
        "confidence": 0.0,

        "lines_of_code": 0,
        "functions": 0,
        "classes": 0,
        "loops": 0,
        "conditionals": 0,
        "branches": 0,
        "max_nesting_depth": 0,
        "parameters": 0,

        "complexity": 0.0,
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
    print(name)
    print("==============================")

    print(f"Complexity:   {output['complexity']:.2f}")
    print(f"Uncertainty:  {output['uncertainty']:.2f}")
    print(f"Ambiguity:    {output['ambiguity']:.2f}")
    print(f"Confidence:   {output['confidence']:.2f}")
    print(f"Escalation:   {output['escalation_score']:.2f}")
    print(
        f"Collaboration: "
        f"{output['collaboration_level'].upper()}"
    )

    return output


def test_simple_debugging_case():

    problem = """
The function should return the sum of two numbers,
but it returns the wrong result.
"""

    code = """
def add(a, b):
    return a - b
"""

    output = run_case(
        "SIMPLE CASE",
        problem,
        code,
    )

    assert output["collaboration_level"] in {
        "single",
        "limited",
        "full",
    }


def test_moderate_debugging_case():

    problem = """
The function processes employee records and should
return the employee with the highest performance score.
The program sometimes returns an incorrect employee.
"""

    code = """
def highest_employee(employees):
    best = None
    best_score = 0

    for employee in employees:
        scores = employee["scores"]

        if len(scores) == 0:
            continue

        total = 0

        for score in scores:
            if score >= 0:
                total += score

        average = total / len(scores)

        if average > best_score:
            best_score = average
            best = employee

    return best
"""

    output = run_case(
        "MODERATE CASE",
        problem,
        code,
    )

    assert output["collaboration_level"] in {
        "single",
        "limited",
        "full",
    }


def test_complex_debugging_case():

    problem = """
The system processes transaction records from multiple
accounts and should identify accounts that violate a
spending threshold. The program sometimes produces
incorrect results when transactions are missing,
duplicated, or processed in different orders.
"""

    code = """
def analyze_accounts(accounts, transactions, threshold):

    account_totals = {}
    processed = set()

    for transaction in transactions:

        transaction_id = transaction["id"]

        if transaction_id in processed:
            continue

        processed.add(transaction_id)

        account_id = transaction["account"]

        if account_id not in account_totals:
            account_totals[account_id] = {
                "total": 0,
                "count": 0,
                "valid": True
            }

        amount = transaction["amount"]

        if amount is None:
            account_totals[account_id]["valid"] = False
            continue

        if amount < 0:
            amount = abs(amount)

        account_totals[account_id]["total"] += amount
        account_totals[account_id]["count"] += 1

    violations = []

    for account_id, data in account_totals.items():

        if not data["valid"]:
            continue

        if data["count"] == 0:
            continue

        average = (
            data["total"] /
            data["count"]
        )

        if average > threshold:

            if account_id in accounts:

                account = accounts[account_id]

                if account.get("active", False):

                    violations.append({
                        "account": account_id,
                        "average": average,
                        "transactions": data["count"]
                    })

    violations.sort(
        key=lambda x: x["average"],
        reverse=True
    )

    return violations
"""

    output = run_case(
        "COMPLEX CASE",
        problem,
        code,
    )

    assert output["collaboration_level"] in {
        "single",
        "limited",
        "full",
    }