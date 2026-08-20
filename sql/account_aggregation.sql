-- account_aggregation.sql
-- Rolls up potential and workload at the rep and territory level.
-- Uses CTEs + window functions to also rank accounts within each rep's book.

-- ============================================================
-- Rep-level rollup: total potential, total workload, account count
-- ============================================================
WITH rep_rollup AS (
    SELECT
        a.current_rep_id                          AS rep_id,
        COUNT(a.account_id)                       AS account_count,
        SUM(a.potential_score_inr)                AS total_potential_inr,
        SUM(a.workload_weight)                    AS total_workload,
        ROUND(AVG(a.potential_score_inr), 2)      AS avg_potential_per_account,
        ROUND(SUM(a.workload_weight)
              / NULLIF(COUNT(a.account_id), 0), 2) AS avg_workload_per_account
    FROM accounts a
    GROUP BY a.current_rep_id
),

-- ============================================================
-- Rank each account within its rep's book by potential (highest first)
-- ============================================================
ranked_accounts AS (
    SELECT
        a.account_id,
        a.account_name,
        a.current_rep_id,
        a.potential_score_inr,
        a.workload_weight,
        RANK() OVER (
            PARTITION BY a.current_rep_id
            ORDER BY a.potential_score_inr DESC
        ) AS potential_rank_in_rep,
        SUM(a.workload_weight) OVER (
            PARTITION BY a.current_rep_id
            ORDER BY a.potential_score_inr DESC
            ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
        ) AS running_workload_total
    FROM accounts a
)

-- ============================================================
-- Final output: rep rollup joined with capacity, flags overloaded reps
-- ============================================================
SELECT
    r.rep_id,
    r.rep_name,
    r.region,
    r.max_workload,
    rr.account_count,
    rr.total_potential_inr,
    rr.total_workload,
    rr.avg_potential_per_account,
    rr.avg_workload_per_account,
    ROUND(rr.total_workload - r.max_workload, 2)  AS workload_over_capacity,
    CASE
        WHEN rr.total_workload > r.max_workload THEN 'Overloaded'
        WHEN rr.total_workload < r.max_workload * 0.6 THEN 'Underutilized'
        ELSE 'Balanced'
    END AS load_status
FROM reps r
LEFT JOIN rep_rollup rr ON r.rep_id = rr.rep_id
ORDER BY workload_over_capacity DESC NULLS LAST;
