"""
optimize.py

Linear programming model that assigns accounts to reps, balancing
workload and revenue potential within tunable tolerance bands.

Refactored into smaller functions so each piece (cost matrix, balance
bounds, LP construction, solving) can be tested or reused independently
— e.g. tune_constraints.py reuses assign_territories() directly, and a
future script could reuse build_cost_matrix() alone for a different
assignment strategy.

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


def build_rep_centroids(accounts: pd.DataFrame, reps: pd.DataFrame) -> pd.DataFrame:
    """Approximate each rep's current 'home base' as the centroid of
    their currently assigned accounts, so we have a location to measure
    reassignment distance against."""
    centroids = accounts.groupby("current_rep_id")[["latitude", "longitude"]].mean()
    centroids = centroids.reindex(reps["rep_id"]).fillna(accounts[["latitude", "longitude"]].mean())
    return centroids


def build_cost_matrix(accounts: pd.DataFrame, reps: pd.DataFrame,
                       centroids: pd.DataFrame) -> dict:
    """Cost[i, j] = distance between account i and rep j's centroid.
    Isolated from assign_territories() so it can be reused or swapped
    for a different distance metric without touching the LP logic."""
    cost = {}
    for _, acc in accounts.iterrows():
        for rep_id in reps["rep_id"]:
            rep_lat, rep_lon = centroids.loc[rep_id, ["latitude", "longitude"]]
            cost[(acc.account_id, rep_id)] = haversine_km(
                acc.latitude, acc.longitude, rep_lat, rep_lon
            )
    return cost


def compute_balance_bounds(accounts: pd.DataFrame, n_reps: int,
                            workload_tolerance: float, potential_tolerance: float) -> dict:
    """Derive the (lo, hi) bound each rep's total workload and total
    potential must fall within, given the dataset average and the
    requested tolerance band."""
    avg_workload = accounts["workload_weight"].sum() / n_reps
    avg_potential = accounts["potential_score_inr"].sum() / n_reps

    return {
        "workload_lo": avg_workload * (1 - workload_tolerance),
        "workload_hi": avg_workload * (1 + workload_tolerance),
        "potential_lo": avg_potential * (1 - potential_tolerance),
        "potential_hi": avg_potential * (1 + potential_tolerance),
    }


def build_lp_problem(accounts: pd.DataFrame, reps: pd.DataFrame,
                      cost: dict, bounds: dict):
    """Construct the LpProblem, decision variables, and all constraints.
    Returns (prob, x) so the caller can solve and extract results."""
    account_ids = accounts["account_id"].tolist()
    rep_ids = reps["rep_id"].tolist()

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

        prob += rep_workload >= bounds["workload_lo"]
        prob += rep_workload <= bounds["workload_hi"]
        prob += rep_potential >= bounds["potential_lo"]
        prob += rep_potential <= bounds["potential_hi"]

    return prob, x


def solve_and_extract(prob, x: dict, account_ids: list, rep_ids: list,
                       time_limit_sec: int):
    """Solve the LP and turn the binary decision variables back into a
    flat (account_id, assigned_rep_id) dataframe."""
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


def assign_territories(accounts: pd.DataFrame, reps: pd.DataFrame,
                        workload_tolerance: float = 0.15,
                        potential_tolerance: float = 0.20,
                        time_limit_sec: int = 60):
    """
    Orchestrates the full balanced-assignment pipeline:
    centroids -> cost matrix -> balance bounds -> LP -> solve -> extract.

    Parameters
    ----------
    workload_tolerance : float
        Allowed deviation from the average workload-per-rep target, e.g.
        0.15 means each rep's workload must fall within +/-15% of average.
    potential_tolerance : float
        Same idea, applied to revenue potential per rep.

    Returns
    -------
    (assignment_df, status) : pd.DataFrame with account_id, assigned_rep_id;
    and the solver's status string ("Optimal", "Not Solved", etc.)
    """
    centroids = build_rep_centroids(accounts, reps)
    cost = build_cost_matrix(accounts, reps, centroids)
    bounds = compute_balance_bounds(accounts, n_reps=len(reps),
                                     workload_tolerance=workload_tolerance,
                                     potential_tolerance=potential_tolerance)
    prob, x = build_lp_problem(accounts, reps, cost, bounds)

    return solve_and_extract(
        prob, x,
        account_ids=accounts["account_id"].tolist(),
        rep_ids=reps["rep_id"].tolist(),
        time_limit_sec=time_limit_sec,
    )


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
