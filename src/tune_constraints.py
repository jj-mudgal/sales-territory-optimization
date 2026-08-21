"""
tune_constraints.py

Sweeps workload_tolerance and potential_tolerance thresholds to find
the tightest feasible balance band before the LP becomes infeasible
or the solver takes too long.

Tighter tolerances = more balanced territories, but at some point the
constraints become infeasible (not enough valid ways to split accounts
while keeping every rep within a very narrow band), or the solver
takes too long to find a solution.

Run directly: python src/tune_constraints.py
"""

import time
import pandas as pd
import pulp

from optimize import load_data, assign_territories, summarize_balance

# candidate tolerance bands to sweep, loosest to tightest
WORKLOAD_TOLERANCES = [0.30, 0.20, 0.15, 0.10, 0.07]
POTENTIAL_TOLERANCES = [0.35, 0.25, 0.20, 0.15, 0.10]

TIME_LIMIT_PER_RUN_SEC = 30


def run_sweep():
    accounts, reps = load_data()
    results = []

    for w_tol, p_tol in zip(WORKLOAD_TOLERANCES, POTENTIAL_TOLERANCES):
        print(f"\nTrying workload_tolerance={w_tol}, potential_tolerance={p_tol} ...")
        start = time.time()

        try:
            assignment, status = assign_territories(
                accounts, reps,
                workload_tolerance=w_tol,
                potential_tolerance=p_tol,
                time_limit_sec=TIME_LIMIT_PER_RUN_SEC,
            )
        except Exception as e:
            print(f"  Failed: {e}")
            continue

        elapsed = round(time.time() - start, 2)

        if status != "Optimal":
            print(f"  Status: {status} (skipping variance calc, no valid solution)")
            results.append({
                "workload_tolerance": w_tol,
                "potential_tolerance": p_tol,
                "status": status,
                "solve_time_sec": elapsed,
                "workload_variance": None,
                "potential_variance": None,
            })
            continue

        after = summarize_balance(accounts, assignment, rep_col="assigned_rep_id")

        results.append({
            "workload_tolerance": w_tol,
            "potential_tolerance": p_tol,
            "status": status,
            "solve_time_sec": elapsed,
            "workload_variance": round(after["total_workload"].var(), 2),
            "potential_variance": round(after["total_potential"].var(), 2),
        })

        print(f"  Status: {status} | solved in {elapsed}s | "
              f"workload_var={results[-1]['workload_variance']} | "
              f"potential_var={results[-1]['potential_variance']}")

    return pd.DataFrame(results)


def recommend_threshold(sweep_df: pd.DataFrame):
    """Pick the tightest tolerance band that still solved to Optimal
    within a reasonable time — the sweet spot between balance and
    solver feasibility."""
    feasible = sweep_df[sweep_df["status"] == "Optimal"]
    if feasible.empty:
        print("No feasible solution found across the sweep — loosen the tolerance range.")
        return None

    # tightest tolerances are at the end of the list, since we swept loose -> tight
    best = feasible.iloc[-1]
    print(f"\nRecommended thresholds: workload_tolerance={best.workload_tolerance}, "
          f"potential_tolerance={best.potential_tolerance} "
          f"(workload_var={best.workload_variance}, potential_var={best.potential_variance})")
    return best


if __name__ == "__main__":
    sweep_results = run_sweep()
    print("\n" + "=" * 60)
    print(sweep_results.to_string(index=False))
    print("=" * 60)
    recommend_threshold(sweep_results)
