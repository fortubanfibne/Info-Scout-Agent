"""
HawkFeedAI — Push Notifier
Handles Feishu Webhook and Email (Resend) push notifications.
"""

import logging
from typing import Optional
import httpx
from .config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()


async def push_to_feishu(title: str, content: str) -> bool:
    """
    Send a message to Feishu via Webhook.
    Returns True if successful.
    """
    webhook_url = settings.feishu_webhook_url
    if not webhook_url:
        logger.info("Feishu webhook URL not configured, skipping push.")
        return False

    payload = {
        "msg_type": "interactive",
        "card": {
            "header": {
                "title": {
                    "tag": "plain_text",
                    "content": f"🦅 {title}",
                },
                "template": "blue",
            },
            "elements": [
                {
                    "tag": "div",
                    "text": {
                        "tag": "lark_md",
                        "content": content[:2000],  # Feishu has content limits
                    },
                },
            ],
        },
    }

    try:
        async with httpx.AsyncClient(timeout=15) as client:
            resp = await client.post(webhook_url, json=payload)
            resp.raise_for_status()
            result = resp.json()
            if result.get("StatusCode") == 0 or result.get("code") == 0:
                logger.info("Feishu push successful.")
                return True
            else:
                logger.warning(f"Feishu push response: {result}")
                return False
    except Exception as e:
        logger.error(f"Feishu push failed: {e}")
        return False


async def push_to_email(
    subject: str,
    html_content: str,
    to_email: Optional[str] = None,
) -> bool:
    """
    Send email via Resend API.
    Returns True if successful.
    """
    api_key = settings.resend_api_key
    if not api_key:
        logger.info("Resend API key not configured, skipping email push.")
        return False

    to = to_email or settings.email_to
    if not to:
        logger.warning("No recipient email configured.")
        return False

    try:
        import resend
        resend.api_key = api_key

        r = resend.Emails.send({
            "from": settings.email_from,
            "to": [to],
            "subject": subject,
            "html": html_content,
        })
        logger.info(f"Email sent successfully: {r}")
        return True
    except Exception as e:
        logger.error(f"Email push failed: {e}")
        return False


async def push_report(title: str, markdown_content: str, html_content: str) -> dict:
    """
    Push report to all configured channels.
    Returns dict of channel -> success.
    """
    results = {}

    # Feishu
    results["feishu"] = await push_to_feishu(title, markdown_content)

    # Email
    results["email"] = await push_to_email(
        subject=f"🦅 {title}",
        html_content=html_content,
    )

    return results
