-- snapshots_schema.sql
-- Pre-computed cache tables for fast API responses.
-- Run once against your Supabase project.

-- metrics_daily: one row per date, aggregate stats pre-computed
CREATE TABLE IF NOT EXISTS metrics_daily (
  date                  DATE PRIMARY KEY,
  dau                   INT DEFAULT 0,
  new_signups           INT DEFAULT 0,
  extension_installs    INT DEFAULT 0,
  watchlist_prompt_users INT DEFAULT 0,
  paywall_reached       INT DEFAULT 0,
  paid_conversions      INT DEFAULT 0,
  total_events          INT DEFAULT 0,
  computed_at           TIMESTAMPTZ DEFAULT NOW()
);

-- user_snapshots: one row per user, all funnel progress + churn pre-computed
CREATE TABLE IF NOT EXISTS user_snapshots (
  distinct_id           TEXT PRIMARY KEY,
  name                  TEXT,
  email                 TEXT,
  plan_type             TEXT,
  country               TEXT,
  city                  TEXT,
  utm_source            TEXT,
  acquisition_source    TEXT,
  first_seen            DATE,
  last_seen             DATE,
  signup_date           DATE,
  total_events          INT DEFAULT 0,
  reached_signup        BOOLEAN DEFAULT FALSE,
  reached_extension     BOOLEAN DEFAULT FALSE,
  reached_watchlist     BOOLEAN DEFAULT FALSE,
  reached_paywall       BOOLEAN DEFAULT FALSE,
  churn_score           INT DEFAULT 0,
  risk_level            TEXT,
  funnel_stage          TEXT,
  user_type             TEXT,
  days_since_last       INT DEFAULT 0,
  computed_at           TIMESTAMPTZ DEFAULT NOW()
);
