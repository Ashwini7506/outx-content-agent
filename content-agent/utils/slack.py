"""
Utility: Slack notifications via Incoming Webhook.
"""

import logging
import os

import requests

logger = logging.getLogger(__name__)

SLACK_WEBHOOK_URL = os.getenv("SLACK_WEBHOOK_URL", "")


def notify(message: str) -> bool:
    """Send a message to Slack. Returns True if successful."""
    if not SLACK_WEBHOOK_URL:
        logger.warning("SLACK_WEBHOOK_URL not set — skipping notification.")
        return False

    try:
        resp = requests.post(SLACK_WEBHOOK_URL, json={"text": message}, timeout=10)
        if resp.status_code == 200:
            logger.info("Slack notification sent.")
            return True
        else:
            logger.warning("Slack returned %d: %s", resp.status_code, resp.text)
            return False
    except Exception as exc:
        logger.error("Slack notification failed: %s", exc)
        return False
