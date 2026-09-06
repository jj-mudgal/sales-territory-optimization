-- ============================================================
-- workload_potential_summary.sql
-- ------------------------------------------------------------
-- Purpose : Three grouped summaries — by region, by account tier,
--           and by region+contract-status — used to spot regional
--           imbalance and revenue at risk from lapsing contracts.
-- Inputs  : accounts, reps
-- Notes   : Each SELECT below is independent and returns its own
--           result set; run them separately if your client only
--           shows the last statement's output.
-- ============================================================

SELECT
    r.region,
    COUNT(DISTINCT r.rep_id)                     AS rep_count,
    COUNT(a.account_id)                          AS account_count,
    SUM(a.potential_score_inr)                   AS total_potential_inr,
    SUM(a.workload_weight)                       AS total_workload,
    ROUND(SUM(a.potential_score_inr)
          / NULLIF(COUNT(DISTINCT r.rep_id), 0), 2)  AS avg_potential_per_rep,
    ROUND(SUM(a.workload_weight)
          / NULLIF(COUNT(DISTINCT r.rep_id), 0), 2)  AS avg_workload_per_rep
FROM reps r
LEFT JOIN accounts a ON a.current_rep_id = r.rep_id
GROUP BY r.region
ORDER BY total_potential_inr DESC;

SELECT
    a.account_tier,
    COUNT(a.account_id)                          AS account_count,
    SUM(a.potential_score_inr)                   AS total_potential_inr,
    ROUND(AVG(a.potential_score_inr), 2)         AS avg_potential_per_account,
    SUM(a.workload_weight)                       AS total_workload,
    -- SUM(...) OVER () with no PARTITION BY treats the whole result
    -- set as one window, giving each tier its share of the grand total
    ROUND(
        100.0 * SUM(a.potential_score_inr)
        / SUM(SUM(a.potential_score_inr)) OVER (), 2
    )                                             AS pct_of_total_potential
FROM accounts a
GROUP BY a.account_tier
ORDER BY total_potential_inr DESC;

SELECT
    r.region,
    a.contract_status,
    COUNT(a.account_id)            AS account_count,
    SUM(a.potential_score_inr)     AS potential_at_stake_inr
FROM accounts a
JOIN reps r ON a.current_rep_id = r.rep_id
WHERE a.contract_status IN ('At Risk', 'Renewal Due')
GROUP BY r.region, a.contract_status
ORDER BY potential_at_stake_inr DESC;

-- Power BI territory performance view
CREATE OR REPLACE VIEW territory_performance AS
SELECT
    current_territory_id AS territory_id,
    COUNT(*) AS account_count,
    ROUND(SUM(workload_weight)::numeric, 2) AS total_workload,
    ROUND(SUM(potential_score_inr)::numeric, 2) AS total_potential,
    ROUND(AVG(workload_weight)::numeric, 2) AS avg_workload,
    ROUND(AVG(potential_score_inr)::numeric, 2) AS avg_potential
FROM accounts
GROUP BY current_territory_id
ORDER BY current_territory_id;