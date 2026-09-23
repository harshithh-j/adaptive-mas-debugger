EVALUATION_DATASET = [
    {
        "id": "debug_001",
        "difficulty": "simple",
        "problem": (
            "The function should return the sum of two numbers, "
            "but it returns the wrong result."
        ),
        "code": """def add(a, b):
    return a - b
""",
        "test_cases": [
            {
                "test_code": """
assert add(2, 3) == 5
"""
            },
            {
                "test_code": """
assert add(10, 7) == 17
"""
            },
        ],
    },

    {
        "id": "debug_002",
        "difficulty": "simple",
        "problem": (
            "The function should return the largest number "
            "in a list."
        ),
        "code": """def find_max(numbers):
    maximum = 0

    for number in numbers:
        if number > maximum:
            maximum = number

    return maximum
""",
        "test_cases": [
            {
                "test_code": """
assert find_max([3, 7, 2, 9]) == 9
"""
            },
            {
                "test_code": """
assert find_max([-5, -2, -10]) == -2
"""
            },
        ],
    },

    {
        "id": "debug_003",
        "difficulty": "moderate",
        "problem": (
            "The function should return the employee with "
            "the highest average performance score."
        ),
        "code": """def highest_employee(employees):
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
""",
        "test_cases": [
            {
                "test_code": """
employees = [
    {"name": "Alice", "scores": [80, 90, 70]},
    {"name": "Bob", "scores": [95, 85, 90]},
]

result = highest_employee(employees)

assert result["name"] == "Bob"
"""
            }
        ],
    },

    {
        "id": "debug_004",
        "difficulty": "moderate",
        "problem": (
            "The function should count the frequency of each "
            "element in a list."
        ),
        "code": """def count_frequency(items):
    frequency = {}

    for item in items:
        if item not in frequency:
            frequency[item] = 0

        frequency[item] += 2

    return frequency
""",
        "test_cases": [
            {
                "test_code": """
result = count_frequency(["a", "b", "a", "c", "a"])

assert result["a"] == 3
assert result["b"] == 1
assert result["c"] == 1
"""
            }
        ],
    },

    {
        "id": "debug_005",
        "difficulty": "complex",
        "problem": (
            "The system processes transaction records from multiple "
            "accounts and should identify accounts that violate a "
            "spending threshold. Duplicate transactions should not "
            "be counted twice."
        ),
        "code": """def analyze_accounts(accounts, transactions, threshold):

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
                "count": 0
            }

        amount = transaction["amount"]

        account_totals[account_id]["total"] += amount
        account_totals[account_id]["count"] += 1

    violations = []

    for account_id, data in account_totals.items():

        average = data["total"] / data["count"]

        if average > threshold:

            if account_id in accounts:

                account = accounts[account_id]

                if account.get("active", False):

                    violations.append({
                        "account": account_id,
                        "average": average,
                        "transactions": data["count"]
                    })

    return violations
""",
        "test_cases": [
            {
                "test_code": """
accounts = {
    "A": {"active": True},
    "B": {"active": True}
}

transactions = [
    {"id": 1, "account": "A", "amount": 100},
    {"id": 1, "account": "A", "amount": 100},
    {"id": 2, "account": "A", "amount": 50},
    {"id": 3, "account": "B", "amount": 20}
]

result = analyze_accounts(
    accounts,
    transactions,
    60
)

assert len(result) == 1
assert result[0]["account"] == "A"
"""
            }
        ],
    },

    {
        "id": "debug_006",
        "difficulty": "complex",
        "problem": (
            "The function should return the shortest path between "
            "two nodes in an unweighted graph."
        ),
        "code": """def shortest_path(graph, start, target):

    queue = [(start, [start])]
    visited = set()

    while queue:

        node, path = queue.pop()

        if node == target:
            return path

        if node in visited:
            continue

        visited.add(node)

        for neighbor in graph.get(node, []):
            queue.insert(0, (neighbor, path + [neighbor]))

    return None
""",
        "test_cases": [
            {
                "test_code": """
graph = {
    "A": ["B", "C"],
    "B": ["D"],
    "C": ["D"],
    "D": []
}

result = shortest_path(graph, "A", "D")

assert len(result) == 3
assert result[0] == "A"
assert result[-1] == "D"
"""
            }
        ],
    },
    {
    "id": "debug_007",
    "difficulty": "complex",
    "problem": "Fix the function so it returns the shortest path between two nodes in an unweighted graph.",
    "code": """
def shortest_path(graph, start, target):
    queue = [(start, [start])]

    while queue:
        node, path = queue.pop(0)

        if node == target:
            return path

        for neighbor in graph.get(node, []):
            if neighbor not in path:
                queue.insert(0, (neighbor, path + [neighbor]))

    return None
""",
    "test_cases": [
        {
            "test_code": """
graph = {
    "A": ["B", "C"],
    "B": ["D"],
    "C": ["D"],
    "D": ["E"],
    "E": []
}

result = shortest_path(graph, "A", "E")

assert len(result) == 3
assert result[0] == "A"
assert result[-1] == "E"
"""
        }
    ],
},
{
    "id": "debug_008",
    "difficulty": "complex",
    "problem": "Fix the function so it merges overlapping intervals and returns the merged intervals in sorted order.",
    "code": """
def merge_intervals(intervals):
    intervals.sort()
    merged = []

    for interval in intervals:
        if not merged or interval[0] > merged[-1][1]:
            merged.append(interval)
        else:
            merged[-1][1] = interval[1]

    return merged
""",
    "test_cases": [
        {
            "test_code": """
intervals = [[1, 3], [2, 6], [8, 10], [9, 12]]

result = merge_intervals(intervals)

assert result == [[1, 6], [8, 12]]
"""
        }
    ],
},
]