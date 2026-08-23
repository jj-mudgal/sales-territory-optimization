-- ============================================================
-- schema.sql
-- ------------------------------------------------------------
-- Purpose : Core relational schema for the territory optimization
--           pipeline -- reps, territories, accounts, and a log table
--           that records every reassignment for auditability.
-- Target  : PostgreSQL (adjust SERIAL/NUMERIC types for other engines)
-- ============================================================
-- schema.sql
-- Core tables for Sales Territory Optimization
-- Designed for PostgreSQL (adjust types slightly if using SQL Server / MySQL)

-- ============================================================
-- Reps
-- ============================================================
CREATE TABLE reps (
    rep_id            SERIAL PRIMARY KEY,
    rep_name          VARCHAR(100) NOT NULL,
    region            VARCHAR(50),
    hire_date         DATE,
    experience_years  NUMERIC(4,1),
    max_workload      NUMERIC(10,2) DEFAULT 100.0,   -- capacity ceiling used by optimization step
    annual_quota_inr  NUMERIC(12,2)
);

-- ============================================================
-- Territories
-- ============================================================
CREATE TABLE territories (
    territory_id    SERIAL PRIMARY KEY,
    territory_name  VARCHAR(100) NOT NULL,
    rep_id          INTEGER REFERENCES reps(rep_id),
    created_date    DATE DEFAULT CURRENT_DATE
);

-- ============================================================
-- Accounts
-- ============================================================
CREATE TABLE accounts (
    account_id              SERIAL PRIMARY KEY,
    account_name            VARCHAR(150) NOT NULL,
    industry                VARCHAR(50),
    city                    VARCHAR(100),
    state                   VARCHAR(100),
    latitude                NUMERIC(9,6) NOT NULL,
    longitude               NUMERIC(9,6) NOT NULL,
    account_tier            VARCHAR(20),              -- Platinum / Gold / Silver / Bronze
    potential_score_inr     NUMERIC(12,2) NOT NULL,    -- estimated annual revenue potential
    workload_weight         NUMERIC(6,2) NOT NULL,     -- relative effort/time required
    employee_count          INTEGER,
    visit_frequency_per_month INTEGER DEFAULT 1,       -- required visits per month
    contract_status         VARCHAR(20),               -- Active / Renewal Due / At Risk / New
    onboarded_date          DATE,
    last_order_date         DATE,
    current_rep_id          INTEGER REFERENCES reps(rep_id),
    current_territory_id    INTEGER REFERENCES territories(territory_id),
    account_manager_notes   TEXT
);

-- ============================================================
-- Territory assignment history (used to compare before/after optimization)
-- ============================================================
CREATE TABLE territory_assignments_log (
    log_id          SERIAL PRIMARY KEY,
    account_id      INTEGER REFERENCES accounts(account_id),
    old_territory_id INTEGER,
    new_territory_id INTEGER,
    old_rep_id      INTEGER,
    new_rep_id      INTEGER,
    changed_at      TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    reason          VARCHAR(255) DEFAULT 'optimization_run'
);

-- ============================================================
-- Indexes for common query patterns
-- ============================================================
CREATE INDEX idx_accounts_territory ON accounts(current_territory_id);
CREATE INDEX idx_accounts_rep ON accounts(current_rep_id);
CREATE INDEX idx_accounts_location ON accounts(latitude, longitude);
CREATE INDEX idx_accounts_tier ON accounts(account_tier);
CREATE INDEX idx_accounts_contract_status ON accounts(contract_status);
