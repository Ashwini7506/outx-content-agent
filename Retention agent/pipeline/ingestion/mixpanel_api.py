"""
mixpanel_api.py
───────────────
Fetches events from the Mixpanel Data Export API for a given date range
and writes normalised rows to Supabase (same tables as mixpanel_csv.py).

Usage:
    python ingestion/mixpanel_api.py --from 2026-03-21 --to 2026-03-22

Credentials read from funnelmind/.env.local:
    MIXPANEL_PROJECT_ID
    MIXPANEL_SERVICE_ACCOUNT_USERNAME
    MIXPANEL_SERVICE_ACCOUNT_SECRET
"""

import os
import sys
import json
import uuid
import argparse
import datetime
import requests
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'funnelmind', '.env.local'))

sys.path.append(str(Path(__file__).resolve().parents[1]))

from warehouse.supabase_client import upsert

# Re-use category map and acquisition classifier from csv module
from ingestion.mixpanel_csv import EVENT_CATEGORIES, classify_acquisition_source

MIXPANEL_EXPORT_URL = "https://data.mixpanel.com/api/2.0/export"


def fetch_events(from_date: str, to_date: str) -> list[dict]:
    """
    Call Mixpanel Data Export API and return list of raw event dicts.
    Response is NDJSON — one JSON object per line.
    """
    project_id = os.environ["MIXPANEL_PROJECT_ID"]
    username   = os.environ["MIXPANEL_SERVICE_ACCOUNT_USERNAME"]
    secret     = os.environ["MIXPANEL_SERVICE_ACCOUNT_SECRET"]

    print(f"Fetching Mixpanel events {from_date} → {to_date} ...")

    resp = requests.get(
        MIXPANEL_EXPORT_URL,
        auth=(username, secret),
        params={
            "project_id": project_id,
            "from_date":  from_date,
            "to_date":    to_date,
        },
        stream=True,
        timeout=120,
    )

    if resp.status_code != 200:
        print(f"  ERROR {resp.status_code}: {resp.text[:500]}")
        sys.exit(1)

    events = []
    for line in resp.iter_lines():
        if line:
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                continue

    print(f"  Fetched {len(events)} raw events from Mixpanel API")
    return events


def parse_events(raw_events: list[dict]) -> tuple[list[dict], list[dict]]:
    """
    Transform Mixpanel NDJSON events into rows for:
        users      — one row per distinct_id (upserted)
        raw_events — one row per event (upserted on insert_id)

    Mixpanel NDJSON format:
        {
          "event": "user_registered",
          "properties": {
            "distinct_id": "12345",
            "time": 1742515200,       # Unix timestamp
            "$insert_id": "abc123",
            "$email": "user@x.com",
            "name": "Alice",
            ...
          }
        }
    """
    users_map: dict[str, dict] = {}
    event_rows: list[dict] = []
    skipped = 0

    for raw in raw_events:
        event_name = raw.get("event", "").strip()
        props      = raw.get("properties", {})
        distinct_id = str(props.get("distinct_id", "")).strip()

        if not distinct_id:
            skipped += 1
            continue

        category = EVENT_CATEGORIES.get(event_name, "Other")
        if category == "SKIP":
            skipped += 1
            continue

        # ── occurred_at from Unix timestamp ──────────────────────────────────
        ts = props.get("time")
        if not ts:
            skipped += 1
            continue
        occurred_at = datetime.datetime.utcfromtimestamp(float(ts)).isoformat() + "Z"

        # ── Build / update user row ───────────────────────────────────────────
        if distinct_id not in users_map:
            users_map[distinct_id] = {"distinct_id": distinct_id}

        user = users_map[distinct_id]

        def maybe_set(field: str, *keys: str):
            for k in keys:
                val = str(props.get(k, "")).strip()
                if val and val.lower() not in ("null", "none", ""):
                    if field not in user or not user[field]:
                        user[field] = val
                    return

        maybe_set("email",    "$email", "email")
        maybe_set("name",     "$name",  "name")
        maybe_set("plan_type","plan_type")
        maybe_set("country",  "$country", "mp_country_code")
        maybe_set("city",     "$city")
        maybe_set("utm_source", "utm_source", "UTM Source")
        maybe_set("initial_referrer", "$initial_referrer", "Initial Referrer")
        maybe_set("initial_referring_domain", "$initial_referring_domain", "Initial Referring Domain")

        # Extension installed flag
        ext = str(props.get("extension_installed", "")).strip().lower()
        if ext in ("true", "1", "yes"):
            user["extension_installed"] = True
        elif "extension_installed" not in user:
            user["extension_installed"] = False

        # Acquisition source (classify once)
        if "acquisition_source" not in user:
            # Build a dict compatible with classify_acquisition_source
            compat = {
                "UTM Source":                  props.get("utm_source", props.get("UTM Source", "")),
                "utm_medium":                  props.get("utm_medium", ""),
                "Initial Referrer":            props.get("$initial_referrer", ""),
                "Initial Referring Domain":    props.get("$initial_referring_domain", ""),
            }
            user["acquisition_source"] = classify_acquisition_source(compat)

        # ── Build event row ───────────────────────────────────────────────────
        insert_id = props.get("$insert_id") or props.get("insert_id") or f"gen-{uuid.uuid4()}"

        # Everything that isn't a core field goes into properties JSON
        core_keys = {
            "distinct_id", "time", "$insert_id", "insert_id",
            "$email", "email", "$name", "name", "plan_type",
            "$country", "mp_country_code", "$city",
            "utm_source", "UTM Source", "utm_medium",
            "$initial_referrer", "$initial_referring_domain",
            "Initial Referrer", "Initial Referring Domain",
            "extension_installed",
        }
        extra_props = {k: v for k, v in props.items() if k not in core_keys}

        event_rows.append({
            "insert_id":      insert_id,
            "distinct_id":    distinct_id,
            "event_name":     event_name,
            "event_category": category,
            "occurred_at":    occurred_at,
            "properties":     json.dumps(extra_props),
        })

    print(f"  Parsed {len(users_map)} unique users")
    print(f"  Parsed {len(event_rows)} events")
    print(f"  Skipped {skipped} (no ID, no timestamp, or noise)")
    return list(users_map.values()), event_rows


def run(from_date: str, to_date: str):
    raw = fetch_events(from_date, to_date)
    user_rows, event_rows = parse_events(raw)

    print("Writing users to Supabase...")
    upsert("users", user_rows, on_conflict="distinct_id")

    print("Writing events to Supabase...")
    # Deduplicate by insert_id before batch insert
    seen_ids: set = set()
    deduped = []
    for e in event_rows:
        eid = e["insert_id"]
        if eid not in seen_ids:
            seen_ids.add(eid)
            deduped.append(e)

    print(f"  After dedup: {len(deduped)} events ({len(event_rows) - len(deduped)} duplicates removed)")

    batch_size = 500
    for i in range(0, len(deduped), batch_size):
        batch = deduped[i : i + batch_size]
        upsert("raw_events", batch, on_conflict="insert_id")
        print(f"  Wrote batch {i // batch_size + 1} ({len(batch)} rows)")

    print("Done.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Fetch Mixpanel events via API and load into Supabase")
    parser.add_argument("--from", dest="from_date", required=True, help="Start date YYYY-MM-DD")
    parser.add_argument("--to",   dest="to_date",   required=True, help="End date YYYY-MM-DD")
    args = parser.parse_args()

    run(args.from_date, args.to_date)
