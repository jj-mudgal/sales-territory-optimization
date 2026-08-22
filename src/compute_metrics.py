"""
compute_metrics.py

Computes before/after workload and revenue-potential variance metrics
by comparing accounts.csv (original assignment) against
outputs/optimized_assignments.csv (optimizer output).

Saves a summary to outputs/balance_metrics.csv and prints a
markdown-formatted table ready to paste into the README's Results section.

Run directly: python src/compute_metrics.py
"""

import pandas as pd
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
OUTPUT_DIR = Path(__file__).resolve().parent.parent / "outputs"


def load_before_after():
    accounts = pd.read_csv(DATA_DIR / "accounts.csv")
    assignment_path = OUTPUT_DIR / "optimized_assignments.csv"

    if not assignment_path.exists():
        raise FileNotFoundError(
            f"{assignment_path} not found — run `python src/optimize.py` first."
        )

    assignment = pd.read_csv(assignment_path)
    merged = accounts.merge(assignment, on="account_id", how="left")
    return merged


def per_rep_summary(merged: pd.DataFrame, rep_col: str):
    return merged.groupby(rep_col).agg(
        total_workload=("workload_weight", "sum"),
        total_potential=("potential_score_inr", "sum"),
        account_count=("account_id", "count"),
    ).reset_index()


def compute_metrics(merged: pd.DataFrame):
    before = per_rep_summary(merged, "current_rep_id")
    after = per_rep_summary(merged, "assigned_rep_id")

    def pct_change(old, new):
        return round(((new - old) / old) * 100, 2) if old else None

    workload_var_before = before["total_workload"].var()
    workload_var_after = after["total_workload"].var()
    potential_var_before = before["total_potential"].var()
    potential_var_after = after["total_potential"].var()

    # spread = max - min per rep, another intuitive "how balanced is this" measure
    workload_spread_before = before["total_workload"].max() - before["total_workload"].min()
    workload_spread_after = after["total_workload"].max() - after["total_workload"].min()

    metrics = pd.DataFrame([
        {
            "metric": "Workload Variance",
            "before": round(workload_var_before, 2),
            "after": round(workload_var_after, 2),
            "pct_change": pct_change(workload_var_before, workload_var_after),
        },
        {
            "metric": "Potential Variance",
            "before": round(potential_var_before, 2),
            "after": round(potential_var_after, 2),
            "pct_change": pct_change(potential_var_before, potential_var_after),
        },
        {
            "metric": "Workload Spread (max-min)",
            "before": round(workload_spread_before, 2),
            "after": round(workload_spread_after, 2),
            "pct_change": pct_change(workload_spread_before, workload_spread_after),
        },
        {
            "metric": "Accounts Reassigned",
            "before": None,
            "after": int((merged["current_rep_id"] != merged["assigned_rep_id"]).sum()),
            "pct_change": None,
        },
    ])
    return metrics


def to_markdown_table(metrics: pd.DataFrame) -> str:
    lines = ["| Metric | Before | After | Change |", "|---|---|---|---|"]
    for _, row in metrics.iterrows():
        pct = row["pct_change"]
        before = row["before"]
        after = row["after"]
        change = f"{pct}%" if pd.notna(pct) else "—"
        before_str = before if pd.notna(before) else "—"
        after_str = after if pd.notna(after) else "—"
        lines.append(f"| {row['metric']} | {before_str} | {after_str} | {change} |")
    return "\n".join(lines)


if __name__ == "__main__":
    merged = load_before_after()
    metrics = compute_metrics(merged)

    OUTPUT_DIR.mkdir(exist_ok=True)
    metrics.to_csv(OUTPUT_DIR / "balance_metrics.csv", index=False)

    print("Saved metrics to outputs/balance_metrics.csv\n")
    print(metrics.to_string(index=False))
    print("\n--- Markdown table (paste into README) ---\n")
    print(to_markdown_table(metrics))
