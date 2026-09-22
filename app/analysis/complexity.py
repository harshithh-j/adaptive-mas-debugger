import ast


def analyze_code_complexity(code: str) -> dict:
    """
    Extract objective structural complexity features
    from Python source code using the AST.
    """

    try:
        tree = ast.parse(code)
    except SyntaxError:
        return {
            "lines_of_code": len(code.splitlines()),
            "functions": 0,
            "classes": 0,
            "loops": 0,
            "conditionals": 0,
            "branches": 0,
            "max_nesting_depth": 0,
            "parameters": 0,
        }

    functions = 0
    classes = 0
    loops = 0
    conditionals = 0
    branches = 0
    parameters = 0
    max_nesting_depth = 0

    def visit(node, depth=0):
        nonlocal functions
        nonlocal classes
        nonlocal loops
        nonlocal conditionals
        nonlocal branches
        nonlocal parameters
        nonlocal max_nesting_depth

        max_nesting_depth = max(max_nesting_depth, depth)

        if isinstance(
            node,
            (ast.FunctionDef, ast.AsyncFunctionDef),
        ):
            functions += 1
            parameters += len(node.args.args)

        elif isinstance(node, ast.ClassDef):
            classes += 1

        elif isinstance(
            node,
            (ast.For, ast.While, ast.AsyncFor),
        ):
            loops += 1

        elif isinstance(node, ast.If):
            conditionals += 1
            branches += 1

        elif isinstance(node, ast.IfExp):
            conditionals += 1

        elif isinstance(
            node,
            (ast.Try, ast.With, ast.AsyncWith),
        ):
            branches += 1

        next_depth = depth

        if isinstance(
            node,
            (
                ast.FunctionDef,
                ast.AsyncFunctionDef,
                ast.ClassDef,
                ast.For,
                ast.While,
                ast.AsyncFor,
                ast.If,
                ast.Try,
                ast.With,
                ast.AsyncWith,
            ),
        ):
            next_depth += 1

        for child in ast.iter_child_nodes(node):
            visit(child, next_depth)

    visit(tree)

    lines_of_code = len(
        [
            line
            for line in code.splitlines()
            if line.strip()
        ]
    )

    return {
        "lines_of_code": lines_of_code,
        "functions": functions,
        "classes": classes,
        "loops": loops,
        "conditionals": conditionals,
        "branches": branches,
        "max_nesting_depth": max_nesting_depth,
        "parameters": parameters,
    }


def calculate_complexity_score(features: dict) -> float:
    """
    Convert structural code features into a normalized
    complexity score between 0 and 1.

    These weights are prototype values and will later
    be validated experimentally.
    """

    score = (
        0.20 * min(features["lines_of_code"] / 100, 1.0)
        + 0.20 * min(features["functions"] / 10, 1.0)
        + 0.10 * min(features["classes"] / 3, 1.0)
        + 0.15 * min(features["loops"] / 5, 1.0)
        + 0.15 * min(features["conditionals"] / 8, 1.0)
        + 0.10 * min(features["branches"] / 8, 1.0)
        + 0.10 * min(features["max_nesting_depth"] / 5, 1.0)
    )

    return round(min(score, 1.0), 4)