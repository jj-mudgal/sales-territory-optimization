-- ============================================================
-- update_territory_assignments.sql
-- ------------------------------------------------------------
-- Purpose : Load the optimizer's output and write it back into
--           the live accounts table, logging every change so the
--           reassignment is auditable after the fact.
-- Inputs  : outputs/optimized_assignments.csv (from src/optimize.py)
-- Run     : AFTER src/optimize.py has produced that CSV.
-- ============================================================
-- update_territory_assignments.sql
-- Loads the optimizer's output (outputs/optimized_assignments.csv) into a
-- staging table, logs the before/after change per account, then updates
-- the live `accounts` table with the new rep + territory assignment.
--
-- Run this AFTER src/optimize.py has produced outputs/optimized_assignments.csv.

-- ============================================================
-- 1. Staging table for the optimizer's output
-- ============================================================
DROP TABLE IF EXISTS optimized_assignments_staging;

CREATE TEMP TABLE optimized_assignments_staging (
    account_id       INTEGER PRIMARY KEY,
    assigned_rep_id  INTEGER NOT NULL
);

-- Load the CSV produced by src/optimize.py
-- (psql-specific; adjust for your client if not using psql)
\copy optimized_assignments_staging (account_id, assigned_rep_id) FROM 'outputs/optimized_assignments.csv' WITH (FORMAT csv, HEADER true);

-- ============================================================
-- 2. Resolve each rep's primary territory
--    (assumes one primary territory per rep, per territories.rep_id)
-- ============================================================
DROP TABLE IF EXISTS rep_territory_map;

CREATE TEMP TABLE rep_territory_map AS
SELECT rep_id, MIN(territory_id) AS territory_id
FROM territories
GROUP BY rep_id;

-- ============================================================
-- 3. Log the change (old vs new rep/territory) before overwriting
-- ============================================================
INSERT INTO territory_assignments_log (
    account_id, old_territory_id, new_territory_id,
    old_rep_id, new_rep_id, reason
)
SELECT
    a.account_id,
    a.current_territory_id       AS old_territory_id,
    rtm.territory_id             AS new_territory_id,
    a.current_rep_id             AS old_rep_id,
    s.assigned_rep_id            AS new_rep_id,
    'optimization_run'           AS reason
FROM accounts a
JOIN optimized_assignments_staging s ON a.account_id = s.account_id
LEFT JOIN rep_territory_map rtm ON rtm.rep_id = s.assigned_rep_id
WHERE a.current_rep_id IS DISTINCT FROM s.assigned_rep_id
   OR a.current_territory_id IS DISTINCT FROM rtm.territory_id;

-- ============================================================
-- 4. Apply the update to the live accounts table
-- ============================================================
UPDATE accounts a
SET
    current_rep_id = s.assigned_rep_id,
    current_territory_id = rtm.territory_id
FROM optimized_assignments_staging s
LEFT JOIN rep_territory_map rtm ON rtm.rep_id = s.assigned_rep_id
WHERE a.account_id = s.account_id;

-- ============================================================
-- 5. Quick sanity check: how many accounts actually moved
-- ============================================================
SELECT COUNT(*) AS accounts_reassigned
FROM territory_assignments_log
WHERE reason = 'optimization_run';
