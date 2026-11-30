import json
from pathlib import Path
from datetime import datetime

from evaluation.dataset import EVALUATION_DATASET
from evaluation.runner import (
    run_single_case,
    run_fixed_case,
    run_adaptive_case,
)


def run_all_experiments():
    results = []

    total_runs = len(EVALUATION_DATASET) * 3
    current_run = 0

    for case in EVALUATION_DATASET:

        configurations = [
            ("single", run_single_case),
            ("fixed", run_fixed_case),
            ("adaptive", run_adaptive_case),
        ]

        for mode, runner in configurations:
            current_run += 1

            print(
                f"\n[{current_run}/{total_runs}] "
                f"Running {case['id']} - {mode}"
            )

            result = runner(case)
            results.append(result)

            print(
                f"Status: {'SUCCESS' if result['success'] else 'FAILED'}"
            )
            print(
                f"Components activated: "
                f"{result['components_activated']}"
            )

    return results


def save_results(results):

    output_dir = Path("results/semester_2")
    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    output_file = output_dir / f"evaluation_results_{timestamp}.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(
            results,
            file,
            indent=4,
        )

    print(f"\nResults saved to: {output_file}")

    return output_file


if __name__ == "__main__":
    results = run_all_experiments()
    save_results(results)