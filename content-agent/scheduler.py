"""
Scheduler: Runs the correct agents at the correct time every day.

Schedule:
  Mon–Fri 12pm → content_calendar_owner.run()   (generate + write content to Notion)
  Saturday 12pm → data_analyzer.run()           (weekly report + email to founder)
  Sunday         → nothing
"""

import logging
from datetime import datetime

from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger

from config.settings import CRON_HOUR, CRON_MINUTE
from agents import content_calendar_owner, data_analyzer

logger = logging.getLogger(__name__)

_scheduler = BlockingScheduler(timezone="UTC")


def _run_daily_agent() -> None:
    """Runs at 12pm Mon–Fri. Generates today's content and writes to Notion."""
    logger.info("Scheduler fired: content_calendar_owner")
    try:
        content_calendar_owner.run()
    except Exception as exc:
        logger.error("content_calendar_owner failed: %s", exc, exc_info=True)


def _run_weekly_analyzer() -> None:
    """Runs at 12pm Saturday. Pulls engagement data and generates weekly report."""
    logger.info("Scheduler fired: data_analyzer")
    try:
        data_analyzer.run()
    except Exception as exc:
        logger.error("data_analyzer failed: %s", exc, exc_info=True)


def start() -> None:
    """Register all jobs and start the blocking scheduler."""
    # Content Calendar Owner — Mon to Fri
    _scheduler.add_job(
        _run_daily_agent,
        trigger=CronTrigger(
            day_of_week="mon-fri",
            hour=CRON_HOUR,
            minute=CRON_MINUTE,
        ),
        id="content_calendar_owner",
        name="Content Calendar Owner (Mon-Fri)",
        replace_existing=True,
        misfire_grace_time=600,  # allow up to 10 min late if system was asleep
    )

    # Data Analyzer — Saturday only
    _scheduler.add_job(
        _run_weekly_analyzer,
        trigger=CronTrigger(
            day_of_week="sat",
            hour=CRON_HOUR,
            minute=CRON_MINUTE,
        ),
        id="data_analyzer",
        name="Data Analyzer (Saturday)",
        replace_existing=True,
        misfire_grace_time=3600,  # report can run up to 1h late on Saturdays
    )

    logger.info(
        "Scheduler started. Daily content at %02d:%02d UTC (Mon-Fri). "
        "Weekly report at %02d:%02d UTC (Saturday).",
        CRON_HOUR, CRON_MINUTE, CRON_HOUR, CRON_MINUTE,
    )
    _scheduler.start()
