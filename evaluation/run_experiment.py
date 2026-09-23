import json
from pathlib import Path

from evaluation.dataset import EVALUATION_DATASET
from evaluation.runner import (
    run_single_case,
    run_fixed_case,
    run_adaptive_case,
)


def run_all_experiments():
    results = []

    for case in EVALUATION_DATASET:
        print(f"\nRunning {case['id']} - single")
        results.append(
            run_single_case(case)
        )

        print(f"\nRunning {case['id']} - fixed")
        results.append(
            run_fixed_case(case)
        )

        print(f"\nRunning {case['id']} - adaptive")
        results.append(
            run_adaptive_case(case)
        )

    return results


def save_results(results):
    output_dir = Path("results")
    output_dir.mkdir(exist_ok=True)

    output_file = output_dir / "evaluation_results.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(
            results,
            file,
            indent=4,
        )

    print(f"\nResults saved to: {output_file}")


if __name__ == "__main__":
    results = run_all_experiments()
    save_results(results)