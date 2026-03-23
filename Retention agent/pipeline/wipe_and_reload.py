"""
wipe_and_reload.py
──────────────────
Wipes raw_events and users tables, then re-ingests Mixpanel data
for a given date range via the API.

Usage:
    python pipeline/wipe_and_reload.py --from 2026-03-15 --to 2026-03-22
"""

import sys
import argparse
import datetime
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))

from warehouse.supabase_client import supabase
from ingestion.mixpanel_api import run as ingest


def wipe():
    print("Wiping raw_events ...")
    supabase.table("raw_events").delete().gte("occurred_at", "2000-01-01").execute()
    print("  raw_events cleared.")

    print("Wiping users ...")
    supabase.table("users").delete().neq("distinct_id", "__never_match__").execute()
    print("  users cleared.")


def date_range(start: str, end: str):
    """Yield each date between start and end inclusive (YYYY-MM-DD strings)."""
    d = datetime.date.fromisoformat(start)
    e = datetime.date.fromisoformat(end)
    while d <= e:
        yield d.isoformat()
        d += datetime.timedelta(days=1)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--from", dest="from_date", required=True)
    parser.add_argument("--to",   dest="to_date",   required=True)
    args = parser.parse_args()

    wipe()

    dates = list(date_range(args.from_date, args.to_date))
    print(f"\nIngesting {len(dates)} days: {dates[0]} → {dates[-1]}\n")

    # Ingest all days in one API call (Mixpanel supports multi-day ranges)
    ingest(args.from_date, args.to_date)

    print("\nComputing snapshots...")
    from compute.snapshots import run as compute_snapshots
    compute_snapshots()
    print("Snapshots computed.")

    print("\nAll done.")
