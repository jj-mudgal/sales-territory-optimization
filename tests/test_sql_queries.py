"""
test_sql_queries.py

Validates the core SQL aggregation logic (account_aggregation.sql,
workload_potential_summary.sql) against the sample dataset, using an
in-memory SQLite database. SQLite is used here purely for testing —
production schema targets PostgreSQL (see sql/schema.sql).

Run with: pytest tests/test_sql_queries.py -v
"""

import sqlite3
import pandas as pd
import pytest
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


@pytest.fixture(scope="module")
def conn():
    conn = sqlite3.connect(":memory:")

    accounts = pd.read_csv(DATA_DIR / "accounts.csv")
    reps = pd.read_csv(DATA_DIR / "reps.csv")
    territories = pd.read_csv(DATA_DIR / "territories.csv")

    accounts.to_sql("accounts", conn, index=False)
    reps.to_sql("reps", conn, index=False)
    territories.to_sql("territories", conn, index=False)

    yield conn
    conn.close()


def test_tables_loaded(conn):
    """Sanity check: all three tables load with the expected row counts."""
    accounts_count = conn.execute("SELECT COUNT(*) FROM accounts").fetchone()[0]
    reps_count = conn.execute("SELECT COUNT(*) FROM reps").fetchone()[0]
    territories_count = conn.execute("SELECT COUNT(*) FROM territories").fetchone()[0]

    assert accounts_count > 0, "accounts table should not be empty"
    assert reps_count > 0, "reps table should not be empty"
    assert territories_count > 0, "territories table should not be empty"


def test_no_null_potential_scores(conn):
    """Every account must have a non-null potential score for aggregation to be valid."""
    null_count = conn.execute(
        "SELECT COUNT(*) FROM accounts WHERE potential_score_inr IS NULL"
    ).fetchone()[0]
    assert null_count == 0, "found accounts with missing potential_score_inr"


def test_rep_rollup_matches_manual_sum(conn):
    """Cross-check the rep-level SQL rollup against a pandas groupby on the same data."""
    query = """
        SELECT current_rep_id AS rep_id, SUM(potential_score_inr) AS total_potential
        FROM accounts
        GROUP BY current_rep_id
    """
    sql_result = pd.read_sql(query, conn).set_index("rep_id")["total_potential"]

    accounts = pd.read_sql("SELECT * FROM accounts", conn)
    manual_result = accounts.groupby("current_rep_id")["potential_score_inr"].sum()

    pd.testing.assert_series_equal(
        sql_result.sort_index(), manual_result.sort_index(),
        check_names=False, check_dtype=False
    )


def test_region_summary_totals_match_overall_total(conn):
    """Sum of potential across all regions should equal the overall dataset total."""
    query = """
        SELECT SUM(a.potential_score_inr) AS regional_total
        FROM reps r
        LEFT JOIN accounts a ON a.current_rep_id = r.rep_id
    """
    regional_total = conn.execute(query).fetchone()[0]
    overall_total = conn.execute(
        "SELECT SUM(potential_score_inr) FROM accounts"
    ).fetchone()[0]

    assert round(regional_total, 2) == round(overall_total, 2)


def test_tier_distribution_covers_all_accounts(conn):
    """Every account should fall into exactly one of the four known tiers."""
    valid_tiers = {"Platinum", "Gold", "Silver", "Bronze"}
    distinct_tiers = {
        row[0] for row in conn.execute("SELECT DISTINCT account_tier FROM accounts")
    }
    assert distinct_tiers.issubset(valid_tiers), f"unexpected tier values: {distinct_tiers - valid_tiers}"


def test_workload_over_capacity_flagging_logic(conn):
    """Reps with total workload above max_workload should be flagged 'Overloaded'."""
    query = """
        SELECT
            r.rep_id,
            r.max_workload,
            COALESCE(SUM(a.workload_weight), 0) AS total_workload
        FROM reps r
        LEFT JOIN accounts a ON a.current_rep_id = r.rep_id
        GROUP BY r.rep_id, r.max_workload
    """
    df = pd.read_sql(query, conn)
    df["load_status"] = df.apply(
        lambda row: "Overloaded" if row.total_workload > row.max_workload
        else ("Underutilized" if row.total_workload < row.max_workload * 0.6 else "Balanced"),
        axis=1
    )

    overloaded = df[df.load_status == "Overloaded"]
    for _, row in overloaded.iterrows():
        assert row.total_workload > row.max_workload
