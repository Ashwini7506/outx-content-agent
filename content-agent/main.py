"""
Entry point — OutX Content Agent.

When deployed on Railway as a cron service, this runs daily at 12pm UTC.
It checks the day and runs the appropriate agent:
  Mon-Fri → content_calendar_owner (generate content → Notion)
  Saturday → data_analyzer (weekly report → Notion)
  Sunday  → nothing

Local usage:
  python main.py               # auto-detect day and run the right agent
  python main.py --run-now     # force content generation for today
  python main.py --analyze     # force data analyzer run
  python main.py --date 2026-03-10  # run content agent for a specific date
"""

import argparse
import sys
from datetime import date

from utils.logger import setup_logging

# Initialise logging before importing anything else
setup_logging()

import logging
logger = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(description="OutX Content Agent")
    parser.add_argument("--run-now",  action="store_true", help="Run content agent once now")
    parser.add_argument("--analyze",  action="store_true", help="Run data analyzer now")
    parser.add_argument("--date",     type=str, default=None, help="Target date YYYY-MM-DD (for --run-now)")
    args = parser.parse_args()

    if args.run_now or args.date:
        # Manual: force content generation
        from agents import content_calendar_owner
        target_date = date.fromisoformat(args.date) if args.date else date.today()
        logger.info("Running content_calendar_owner for %s", target_date)
        content_calendar_owner.run(target_date=target_date)

    elif args.analyze:
        # Manual: force data analyzer
        from agents import data_analyzer
        logger.info("Running data_analyzer now.")
        data_analyzer.run()

    else:
        # Auto mode (Railway cron): check the day and run the right agent
        today = date.today()
        day_name = today.strftime("%A")
        logger.info("Auto mode — today is %s (%s)", day_name, today)

        if day_name == "Saturday":
            from agents import data_analyzer
            logger.info("Saturday — running data_analyzer.")
            data_analyzer.run()

        elif day_name == "Sunday":
            logger.info("Sunday — nothing to do.")

        else:
            from agents import content_calendar_owner
            logger.info("%s — running content_calendar_owner.", day_name)
            content_calendar_owner.run()

    logger.info("Done.")


if __name__ == "__main__":
    main()
