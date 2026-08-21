"""
optimize.py

Linear programming model that assigns accounts to reps, balancing
workload and revenue potential within tunable tolerance bands.

Approach:
- Binary decision variable x[i, j] = 1 if account i is assigned to rep j
- Hard constraint: every account assigned to exactly one rep
- Soft-bounded constraints: each rep's total workload and total potential
  must fall within (target ± tolerance), where target is the dataset
  average per rep
- Objective: minimize total reassignment "distance" (a stand-in cost that
  penalizes moving accounts far from their current rep) while satisfying
  the balance constraints

Run directly: python src/optimize.py
"""

import pandas as pd
import numpy as np
import pulp
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
OUTPUT_DIR = Path(__file__).resolve().parent.parent / "outputs"


def load_data():
    accounts = pd.read_csv(DATA_DIR / "accounts.csv")
    reps = pd.read_csv(DATA_DIR / "reps.csv")
    return accounts, reps


def haversine_km(lat1, lon1, lat2, lon2):
    """Approximate distance between two lat/lon points, used as a proxy
    for reassignment cost (moving an account to a geographically distant
    rep is penalized more)."""
    R = 6371.0
    lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = np.sin(dlat / 2) ** 2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon / 2) ** 2
    return R * 2 * np.arcsin(np.sqrt(a))


def build_rep_centroids(accounts, reps):
    """Approximate each rep's current 'home base' as the centroid of
    their currently assigned accounts, so we have a location to measure
    reassignment distance against."""
    centroids = accounts.groupby("current_rep_id")[["latitude", "longitude"]].mean()
    centroids = centroids.reindex(reps["rep_id"]).fillna(accounts[["latitude", "longitude"]].mean())
    return centroids


def assign_territories(accounts: pd.DataFrame, reps: pd.DataFrame,
                        workload_tolerance: float = 0.15,
                        potential_tolerance: float = 0.20,
                        time_limit_sec: int = 60):
    """
    Solve the balanced assignment problem.

    Parameters
    ----------
    workload_tolerance : float
        Allowed deviation from the average workload-per-rep target, e.g.
        0.15 means each rep's workload must fall within +/-15% of average.
    potential_tolerance : float
        Same idea, applied to revenue potential per rep.

    Returns
    -------
    pd.DataFrame with account_id, assigned_rep_id
    """
    account_ids = accounts["account_id"].tolist()
    rep_ids = reps["rep_id"].tolist()

    centroids = build_rep_centroids(accounts, reps)

    # cost[i, j] = distance between account i and rep j's centroid
    cost = {}
    for _, acc in accounts.iterrows():
        for rep_id in rep_ids:
            rep_lat, rep_lon = centroids.loc[rep_id, ["latitude", "longitude"]]
            cost[(acc.account_id, rep_id)] = haversine_km(
                acc.latitude, acc.longitude, rep_lat, rep_lon
            )

    n_reps = len(rep_ids)
    avg_workload = accounts["workload_weight"].sum() / n_reps
    avg_potential = accounts["potential_score_inr"].sum() / n_reps

    workload_lo = avg_workload * (1 - workload_tolerance)
    workload_hi = avg_workload * (1 + workload_tolerance)
    potential_lo = avg_potential * (1 - potential_tolerance)
    potential_hi = avg_potential * (1 + potential_tolerance)

    prob = pulp.LpProblem("Territory_Balancing", pulp.LpMinimize)

    x = {
        (i, j): pulp.LpVariable(f"x_{i}_{j}", cat="Binary")
        for i in account_ids for j in rep_ids
    }

    # objective: minimize total reassignment distance
    prob += pulp.lpSum(cost[(i, j)] * x[(i, j)] for i in account_ids for j in rep_ids)

    # each account assigned to exactly one rep
    for i in account_ids:
        prob += pulp.lpSum(x[(i, j)] for j in rep_ids) == 1

    workload_map = accounts.set_index("account_id")["workload_weight"].to_dict()
    potential_map = accounts.set_index("account_id")["potential_score_inr"].to_dict()

    for j in rep_ids:
        rep_workload = pulp.lpSum(workload_map[i] * x[(i, j)] for i in account_ids)
        rep_potential = pulp.lpSum(potential_map[i] * x[(i, j)] for i in account_ids)

        prob += rep_workload >= workload_lo
        prob += rep_workload <= workload_hi
        prob += rep_potential >= potential_lo
        prob += rep_potential <= potential_hi

    solver = pulp.PULP_CBC_CMD(msg=False, timeLimit=time_limit_sec)
    prob.solve(solver)

    status = pulp.LpStatus[prob.status]
    print(f"Solver status: {status}")

    results = []
    for i in account_ids:
        for j in rep_ids:
            if pulp.value(x[(i, j)]) == 1:
                results.append({"account_id": i, "assigned_rep_id": j})
                break

    return pd.DataFrame(results), status


def summarize_balance(accounts: pd.DataFrame, assignment: pd.DataFrame, rep_col: str):
    """Compute per-rep workload/potential totals for before/after comparison."""
    merged = accounts.merge(assignment, on="account_id", how="left") if rep_col not in accounts.columns else accounts
    group_col = rep_col if rep_col in accounts.columns else "assigned_rep_id"
    summary = merged.groupby(group_col).agg(
        total_workload=("workload_weight", "sum"),
        total_potential=("potential_score_inr", "sum"),
        account_count=("account_id", "count"),
    ).reset_index()
    return summary


if __name__ == "__main__":
    accounts, reps = load_data()

    print("Solving balanced territory assignment...")
    assignment, status = assign_territories(
        accounts, reps,
        workload_tolerance=0.15,
        potential_tolerance=0.20,
    )

    OUTPUT_DIR.mkdir(exist_ok=True)
    assignment.to_csv(OUTPUT_DIR / "optimized_assignments.csv", index=False)

    before = summarize_balance(accounts, assignment, rep_col="current_rep_id")
    after = summarize_balance(accounts, assignment, rep_col="assigned_rep_id")

    print("\nWorkload variance BEFORE optimization:", before["total_workload"].var())
    print("Workload variance AFTER optimization:", after["total_workload"].var())
    print("\nPotential variance BEFORE optimization:", before["total_potential"].var())
    print("Potential variance AFTER optimization:", after["total_potential"].var())

    print(f"\nSaved assignment to {OUTPUT_DIR / 'optimized_assignments.csv'}")
