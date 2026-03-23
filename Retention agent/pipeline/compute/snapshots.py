"""
snapshots.py
────────────
Pre-computes metrics_daily and user_snapshots tables so the API routes
can read single rows instead of paginating through 47k raw_events rows.

Run from the repo root:
    python3 pipeline/compute/snapshots.py

Or call run() from wipe_and_reload.py after ingestion completes.
"""

import sys
import os
from datetime import datetime, timezone, timedelta
from pathlib import Path

# Allow imports from the pipeline package
sys.path.append(str(Path(__file__).resolve().parent.parent))

from warehouse.supabase_client import supabase, upsert

# ── Event category sets ────────────────────────────────────────────────────────

REGISTRATION = [
    "user_registered",
    "Register Button Clicked",
    "google_signup_button_clicked_register_page",
    "submit_button_clicked_register_page",
    "register_page_otp_sent",
]

EXTENSION = ["extension_page_extension_installed"]

WATCHLIST_PROMPT = [
    "prompt_flow_completed",
    "prompt_loading_modal_shown",
    "viewed_watchlist_details_page",
    "viewed_reddit_watchlist_details_page",
    "viewed_lists_page",
    "watchlist_sidebar_clicked",
    "filter_label_used",
    "filter_show_interactions_used",
    "filter_posted_date_used",
]

PAYMENT = [
    "payment_modal_modal_viewed",
    "payment_modal_plan_viewed",
    "payment_modal_payment_button_clicked",
    "payment_modal_trial_button_clicked",
    "payment_modal_checkout_completed",
    "ai_onboarding_modal_billing_screen_shown",
    "post_onboarding_modal_billing_screen_shown",
]

IN_APP = [
    "viewed_dashboard_page",
    "extension_page_viewed",
    "extension_page_extension_installed",
    "ai_onboarding_modal_listen_screen_viewed",
    "ai_onboarding_modal_start_listening_clicked",
    "ai_onboarding_modal_suggestion_card_clicked",
    "ai_onboarding_modal_extension_screen_viewed",
    "post_onboarding_modal_tour_modal_opened",
    "post_onboarding_modal_card_selected",
    "viewed_watchlist_details_page",
    "viewed_reddit_watchlist_details_page",
    "viewed_lists_page",
    "prompt_flow_completed",
    "prompt_loading_modal_shown",
    "filter_label_used",
    "filter_show_interactions_used",
    "filter_posted_date_used",
    "watchlist_sidebar_clicked",
] + PAYMENT

REGISTRATION_SET    = set(REGISTRATION)
EXTENSION_SET       = set(EXTENSION)
WATCHLIST_PROMPT_SET = set(WATCHLIST_PROMPT)
PAYMENT_SET         = set(PAYMENT)
IN_APP_SET          = set(IN_APP)


# ── Churn score ────────────────────────────────────────────────────────────────

def churn_score(stage: str, days_since_last: int, total_events: int, plan: str) -> int:
    """
    Returns a 0-100 churn risk score.
    Higher = more likely to churn.
    """
    s = 0
    stage_w = {
        "Payment": 0,
        "Watchlist / Prompts": 10,
        "AI Onboarding": 20,
        "Got Into App": 28,
        "Signed Up": 35,
        "Unknown": 30,
    }
    s += stage_w.get(stage, 30)
    s += min(days_since_last * 9, 35)
    if total_events < 5:
        s += 15
    elif total_events < 15:
        s += 8
    elif total_events < 30:
        s += 3
    p = plan.lower() if plan else ""
    if any(k in p for k in ["paid", "premium", "pro", "business"]):
        s += 0
    elif p in ("—", "", "unknown"):
        s += 15
    else:
        s += 10
    return min(round(s), 100)


# ── Funnel stage ───────────────────────────────────────────────────────────────

def funnel_stage(events_set: set) -> str:
    """
    Returns the deepest funnel stage the user has reached.
    """
    if any(e in events_set for e in PAYMENT):
        return "Payment"
    if any(e in events_set for e in WATCHLIST_PROMPT):
        return "Watchlist / Prompts"
    if any(e in events_set for e in [
        "ai_onboarding_modal_listen_screen_viewed",
        "ai_onboarding_modal_extension_screen_viewed",
        "post_onboarding_modal_tour_modal_opened",
    ]):
        return "AI Onboarding"
    if any(e in events_set for e in IN_APP):
        return "Got Into App"
    if any(e in events_set for e in REGISTRATION):
        return "Signed Up"
    return "Unknown"


# ── Risk level ─────────────────────────────────────────────────────────────────

def risk_level(score: int) -> str:
    if score >= 61:
        return "critical"
    if score >= 31:
        return "at-risk"
    return "healthy"


# ── Data loading ───────────────────────────────────────────────────────────────

def load_all(table: str, columns: str, page_size: int = 5000) -> list[dict]:
    """
    Load all rows from a Supabase table in pages, bypassing the 1000-row cap.
    """
    rows = []
    offset = 0
    while True:
        result = (
            supabase.table(table)
            .select(columns)
            .range(offset, offset + page_size - 1)
            .execute()
        )
        batch = result.data or []
        rows.extend(batch)
        print(f"  [{table}] loaded {len(rows)} rows...", end="\r")
        if len(batch) < page_size:
            break
        offset += page_size
    print(f"  [{table}] loaded {len(rows)} rows total.      ")
    return rows


# ── Main compute ───────────────────────────────────────────────────────────────

def run():
    print("=== Snapshot Compute ===")

    # ── Load raw data ──────────────────────────────────────────────────────────
    print("\nLoading raw_events...")
    raw_events = load_all(
        "raw_events",
        "distinct_id, event_name, occurred_at, properties, event_category",
    )

    print("\nLoading users...")
    users_raw = load_all(
        "users",
        "distinct_id, name, email, plan_type, city, country, utm_source, acquisition_source",
    )

    # ── Build user profile lookup keyed by distinct_id ─────────────────────────
    user_profile: dict[str, dict] = {}
    for u in users_raw:
        user_profile[u["distinct_id"]] = {
            "name":               u.get("name") or "",
            "email":              u.get("email") or "",
            "plan_type":          u.get("plan_type") or "",
            "city":               u.get("city") or "",
            "country":            u.get("country") or "",
            "utm_source":         u.get("utm_source") or u.get("acquisition_source") or "",
            "acquisition_source": u.get("acquisition_source") or "",
        }

    def pick(current: str, candidate: str) -> str:
        """Keep first non-empty non-null value."""
        if current and current != "null":
            return current
        c = (candidate or "").strip()
        return c if c and c != "null" else current

    # ── Accumulate per-device stats ────────────────────────────────────────────
    print("\nAccumulating device stats...")

    # device_acc[device_id] = dict of running totals
    device_acc: dict[str, dict] = {}
    # global max timestamp — used as "now" for days_since_last
    global_max_ts: int = 0

    for ev in raw_events:
        distinct_id: str = ev["distinct_id"]
        event_name:  str = ev["event_name"]
        occurred_at: str = ev["occurred_at"]  # ISO string like "2026-03-15T12:34:56+00:00"
        props_raw        = ev.get("properties") or {}

        # Parse properties
        if isinstance(props_raw, str):
            import json
            try:
                props = json.loads(props_raw)
            except Exception:
                props = {}
        else:
            props = props_raw if isinstance(props_raw, dict) else {}

        # Resolve device_id: anonymous events use Device ID from properties
        if distinct_id.startswith("$device:"):
            device_id = (props.get("Device ID") or distinct_id).strip()
        else:
            device_id = distinct_id

        # Parse timestamp
        try:
            ts = int(datetime.fromisoformat(occurred_at.replace("Z", "+00:00")).timestamp())
        except Exception:
            ts = 0
        if ts > global_max_ts:
            global_max_ts = ts

        date_str = occurred_at[:10]  # "YYYY-MM-DD" UTC date

        if device_id not in device_acc:
            device_acc[device_id] = {
                "events":       set(),
                "distinct_ids": set(),
                "first_ts":     ts,
                "last_ts":      ts,
                "first_date":   date_str,
                "last_date":    date_str,
                "total_events": 0,
                "signup_date":  None,  # UTC date of user_registered event
                "name":         "",
                "email":        "",
                "plan_type":    "",
                "city":         "",
                "country":      "",
                "utm_source":   "",
                "acquisition_source": "",
            }

        acc = device_acc[device_id]
        acc["events"].add(event_name)
        acc["distinct_ids"].add(distinct_id)
        acc["total_events"] += 1

        if ts < acc["first_ts"]:
            acc["first_ts"]   = ts
            acc["first_date"] = date_str
        if ts > acc["last_ts"]:
            acc["last_ts"]   = ts
            acc["last_date"] = date_str

        # Track signup date from user_registered event (UTC date)
        if event_name == "user_registered" and acc["signup_date"] is None:
            acc["signup_date"] = date_str
        elif event_name == "user_registered" and date_str < acc["signup_date"]:
            acc["signup_date"] = date_str  # keep earliest

        # Merge user profile from identified distinct_id
        prof = user_profile.get(distinct_id)
        if prof:
            acc["name"]               = pick(acc["name"],               prof["name"])
            acc["email"]              = pick(acc["email"],              prof["email"])
            acc["plan_type"]          = pick(acc["plan_type"],          prof["plan_type"])
            acc["city"]               = pick(acc["city"],               prof["city"])
            acc["country"]            = pick(acc["country"],            prof["country"])
            acc["utm_source"]         = pick(acc["utm_source"],         prof["utm_source"])
            acc["acquisition_source"] = pick(acc["acquisition_source"], prof["acquisition_source"])

    # "now" for recency = latest event in the entire dataset
    now_ts = global_max_ts or int(datetime.now(timezone.utc).timestamp())

    print(f"  {len(device_acc)} distinct devices found.")

    # ── Build user_snapshots rows ──────────────────────────────────────────────
    print("\nBuilding user_snapshots...")
    snapshot_rows: list[dict] = []

    for device_id, acc in device_acc.items():
        events_set = acc["events"]
        days_since  = max(0, (now_ts - acc["last_ts"]) // 86400)
        plan        = acc["plan_type"] or "—"
        stage       = funnel_stage(events_set)
        score       = churn_score(stage, days_since, acc["total_events"], plan)

        # Determine user_type: new = has a registration event
        is_new = any(e in events_set for e in REGISTRATION)
        user_type = "new" if is_new else "old"

        # Only the first identified distinct_id is the primary key.
        # For purely anonymous devices, device_id is the "$device:..." string.
        snapshot_rows.append({
            "distinct_id":        device_id,
            "name":               acc["name"] or None,
            "email":              acc["email"] or None,
            "plan_type":          acc["plan_type"] or None,
            "country":            acc["country"] or None,
            "city":               acc["city"] or None,
            "utm_source":         acc["utm_source"] or None,
            "acquisition_source": acc["acquisition_source"] or None,
            "first_seen":         acc["first_date"],
            "last_seen":          acc["last_date"],
            "signup_date":        acc["signup_date"],
            "total_events":       acc["total_events"],
            "reached_signup":     any(e in events_set for e in REGISTRATION),
            "reached_extension":  any(e in events_set for e in EXTENSION),
            "reached_watchlist":  any(e in events_set for e in WATCHLIST_PROMPT),
            "reached_paywall":    any(e in events_set for e in PAYMENT),
            "churn_score":        score,
            "risk_level":         risk_level(score),
            "funnel_stage":       stage,
            "user_type":          user_type,
            "days_since_last":    days_since,
            "computed_at":        datetime.now(timezone.utc).isoformat(),
        })

    print(f"  {len(snapshot_rows)} user_snapshot rows prepared.")

    # ── Build metrics_daily rows ───────────────────────────────────────────────
    print("\nBuilding metrics_daily...")

    # Per-date sets for DAU, new signups, extension installs, etc.
    date_in_app:      dict[str, set] = {}   # device_ids active in-app per date
    date_signups:     dict[str, set] = {}   # device_ids that signed up per date
    date_extensions:  dict[str, set] = {}   # device_ids that installed extension per date
    date_watchlist:   dict[str, set] = {}   # device_ids that used watchlist per date
    date_paywall:     dict[str, set] = {}   # device_ids that reached paywall per date
    date_paid:        dict[str, set] = {}   # device_ids that completed payment per date
    date_total:       dict[str, int] = {}   # total event count per date

    for ev in raw_events:
        distinct_id: str = ev["distinct_id"]
        event_name:  str = ev["event_name"]
        occurred_at: str = ev["occurred_at"]
        props_raw        = ev.get("properties") or {}

        if isinstance(props_raw, str):
            import json
            try:
                props = json.loads(props_raw)
            except Exception:
                props = {}
        else:
            props = props_raw if isinstance(props_raw, dict) else {}

        device_id = (props.get("Device ID") or distinct_id).strip() if distinct_id.startswith("$device:") else distinct_id
        date_str  = occurred_at[:10]

        date_total[date_str] = date_total.get(date_str, 0) + 1

        if event_name in IN_APP_SET or event_name in REGISTRATION_SET:
            date_in_app.setdefault(date_str, set()).add(device_id)

        if event_name in REGISTRATION_SET:
            date_signups.setdefault(date_str, set()).add(device_id)

        if event_name in EXTENSION_SET:
            date_extensions.setdefault(date_str, set()).add(device_id)

        if event_name in WATCHLIST_PROMPT_SET:
            date_watchlist.setdefault(date_str, set()).add(device_id)

        if event_name in PAYMENT_SET:
            date_paywall.setdefault(date_str, set()).add(device_id)

        if event_name == "payment_modal_checkout_completed":
            date_paid.setdefault(date_str, set()).add(device_id)

    all_dates = sorted(
        set(date_in_app) | set(date_signups) | set(date_extensions)
        | set(date_watchlist) | set(date_paywall) | set(date_total)
    )

    metrics_rows: list[dict] = []
    for date_str in all_dates:
        metrics_rows.append({
            "date":                   date_str,
            "dau":                    len(date_in_app.get(date_str, set())),
            "new_signups":            len(date_signups.get(date_str, set())),
            "extension_installs":     len(date_extensions.get(date_str, set())),
            "watchlist_prompt_users": len(date_watchlist.get(date_str, set())),
            "paywall_reached":        len(date_paywall.get(date_str, set())),
            "paid_conversions":       len(date_paid.get(date_str, set())),
            "total_events":           date_total.get(date_str, 0),
            "computed_at":            datetime.now(timezone.utc).isoformat(),
        })

    print(f"  {len(metrics_rows)} metrics_daily rows prepared.")

    # ── Upsert to Supabase ─────────────────────────────────────────────────────
    BATCH = 500

    print("\nUpserting metrics_daily...")
    for i in range(0, len(metrics_rows), BATCH):
        batch = metrics_rows[i : i + BATCH]
        upsert("metrics_daily", batch, on_conflict="date")
        print(f"  metrics_daily: {min(i + BATCH, len(metrics_rows))}/{len(metrics_rows)}", end="\r")
    print(f"  metrics_daily: {len(metrics_rows)}/{len(metrics_rows)} done.      ")

    print("\nUpserting user_snapshots...")
    for i in range(0, len(snapshot_rows), BATCH):
        batch = snapshot_rows[i : i + BATCH]
        upsert("user_snapshots", batch, on_conflict="distinct_id")
        print(f"  user_snapshots: {min(i + BATCH, len(snapshot_rows))}/{len(snapshot_rows)}", end="\r")
    print(f"  user_snapshots: {len(snapshot_rows)}/{len(snapshot_rows)} done.      ")

    print("\n=== Snapshot compute complete. ===")


if __name__ == "__main__":
    run()
