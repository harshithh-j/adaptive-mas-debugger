import json
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


# --------------------------------------------------
# Paths
# --------------------------------------------------

RESULTS_DIR = Path("results/semester_2")
OUTPUT_DIR = RESULTS_DIR / "report_assets"
FIGURES_DIR = OUTPUT_DIR / "figures"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
FIGURES_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# Load latest Semester 2 results
# --------------------------------------------------

result_files = sorted(
    RESULTS_DIR.glob("evaluation_results_*.json"),
    key=lambda path: path.stat().st_mtime,
)

if not result_files:
    raise FileNotFoundError(
        "No Semester 2 evaluation results found. "
        "Run evaluation/run_experiment.py first."
    )

RESULTS_FILE = result_files[-1]

print(f"Loading results from: {RESULTS_FILE}")

with open(RESULTS_FILE, "r", encoding="utf-8") as file:
    results = json.load(file)

if not results:
    raise ValueError("The evaluation results file is empty.")

df = pd.DataFrame(results)


# --------------------------------------------------
# Validate required columns
# --------------------------------------------------

required_columns = [
    "case_id",
    "mode",
    "success",
    "test_pass_rate",
    "llm_calls",
    "llm_time_seconds",
    "correction_attempts",
    "components_activated",
    "collaboration_level",
    "escalation_score",
]

missing_columns = [
    column
    for column in required_columns
    if column not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required result columns: {missing_columns}"
    )


# --------------------------------------------------
# 1. Per-case results
# --------------------------------------------------

per_case = df[
    [
        "case_id",
        "mode",
        "success",
        "test_pass_rate",
        "llm_calls",
        "llm_time_seconds",
        "correction_attempts",
        "components_activated",
        "collaboration_level",
        "escalation_score",
    ]
].copy()

per_case.to_csv(
    OUTPUT_DIR / "per_case_results.csv",
    index=False,
)


# --------------------------------------------------
# 2. Summary results
# --------------------------------------------------

summary = (
    df.groupby("mode")
    .agg(
        cases=("case_id", "count"),
        successful_cases=("success", "sum"),
        success_rate=("success", "mean"),
        average_test_pass_rate=("test_pass_rate", "mean"),
        total_llm_calls=("llm_calls", "sum"),
        average_llm_calls=("llm_calls", "mean"),
        total_llm_time_seconds=("llm_time_seconds", "sum"),
        average_llm_time_seconds=("llm_time_seconds", "mean"),
        total_corrections=("correction_attempts", "sum"),
        total_components_activated=("components_activated", "sum"),
        average_components_activated=("components_activated", "mean"),
    )
    .reset_index()
)

summary["success_rate"] *= 100

summary.to_csv(
    OUTPUT_DIR / "summary_results.csv",
    index=False,
)


# --------------------------------------------------
# 3. Adaptive routing results
# --------------------------------------------------

adaptive = df[df["mode"] == "adaptive"].copy()

routing = (
    adaptive.groupby("collaboration_level")
    .agg(
        cases=("case_id", "count"),
        average_escalation_score=("escalation_score", "mean"),
        successful_cases=("success", "sum"),
        average_components_activated=("components_activated", "mean"),
    )
    .reset_index()
)

routing.to_csv(
    OUTPUT_DIR / "adaptive_routing_results.csv",
    index=False,
)


# --------------------------------------------------
# 4. Success rate figure
# --------------------------------------------------

plt.figure()

plt.bar(
    summary["mode"],
    summary["success_rate"],
)

plt.ylabel("Success Rate (%)")
plt.xlabel("Evaluation Mode")
plt.title("Debugging Success Rate by Evaluation Mode")
plt.ylim(0, 100)
plt.tight_layout()

plt.savefig(
    FIGURES_DIR / "success_rate.png",
    dpi=300,
    bbox_inches="tight",
)

plt.close()


# --------------------------------------------------
# 5. LLM calls figure
# --------------------------------------------------

plt.figure()

plt.bar(
    summary["mode"],
    summary["total_llm_calls"],
)

plt.ylabel("Total LLM Calls")
plt.xlabel("Evaluation Mode")
plt.title("LLM Calls by Evaluation Mode")

plt.tight_layout()

plt.savefig(
    FIGURES_DIR / "llm_calls.png",
    dpi=300,
    bbox_inches="tight",
)

plt.close()


# --------------------------------------------------
# 6. LLM time figure
# --------------------------------------------------

plt.figure()

plt.bar(
    summary["mode"],
    summary["total_llm_time_seconds"],
)

plt.ylabel("Total LLM Time (seconds)")
plt.xlabel("Evaluation Mode")
plt.title("LLM Generation Time by Evaluation Mode")

plt.tight_layout()

plt.savefig(
    FIGURES_DIR / "llm_time.png",
    dpi=300,
    bbox_inches="tight",
)

plt.close()


# --------------------------------------------------
# 7. Adaptive routing distribution
# --------------------------------------------------

routing_counts = adaptive["collaboration_level"].value_counts()

plt.figure()

plt.bar(
    routing_counts.index,
    routing_counts.values,
)

plt.ylabel("Number of Cases")
plt.xlabel("Collaboration Level")
plt.title("Adaptive Collaboration Routing Distribution")

plt.tight_layout()

plt.savefig(
    FIGURES_DIR / "routing_distribution.png",
    dpi=300,
    bbox_inches="tight",
)

plt.close()


# --------------------------------------------------
# 8. Escalation scores
# --------------------------------------------------

plt.figure()

plt.bar(
    adaptive["case_id"],
    adaptive["escalation_score"],
)

plt.axhline(
    0.35,
    linestyle="--",
    label="Limited threshold",
)

plt.axhline(
    0.65,
    linestyle="--",
    label="Full threshold",
)

plt.ylabel("Escalation Score")
plt.xlabel("Debugging Case")
plt.title("Adaptive Escalation Scores")
plt.legend()

plt.tight_layout()

plt.savefig(
    FIGURES_DIR / "escalation_scores.png",
    dpi=300,
    bbox_inches="tight",
)

plt.close()


# --------------------------------------------------
# 9. Component activation comparison
# --------------------------------------------------

plt.figure()

plt.bar(
    summary["mode"],
    summary["average_components_activated"],
)

plt.ylabel("Average Component Executions")
plt.xlabel("Evaluation Mode")
plt.title("Average Workflow Component Executions")

plt.tight_layout()

plt.savefig(
    FIGURES_DIR / "component_activations.png",
    dpi=300,
    bbox_inches="tight",
)

plt.close()


print("\nReport assets generated successfully.")
print(f"\nSource results: {RESULTS_FILE}")
print(f"Output directory: {OUTPUT_DIR}")
print(f"Figures directory: {FIGURES_DIR}")

print("\nGenerated tables:")
print("  - per_case_results.csv")
print("  - summary_results.csv")
print("  - adaptive_routing_results.csv")

print("\nGenerated figures:")
print("  - success_rate.png")
print("  - llm_calls.png")
print("  - llm_time.png")
print("  - routing_distribution.png")
print("  - escalation_scores.png")
print("  - component_activations.png")