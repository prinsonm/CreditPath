import json
import logging
from typing import Any

logger = logging.getLogger(__name__)


class InvalidMessageError(ValueError):
    pass


def parse_message(body: bytes) -> dict[str, Any]:
    try:
        payload = json.loads(body)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise InvalidMessageError("body is not valid JSON") from exc
    if not isinstance(payload, dict) or not isinstance(payload.get("type"), str):
        raise InvalidMessageError("message must be an object with a string 'type'")
    return payload


def on_message(channel: Any, method: Any, _properties: Any, body: bytes) -> None:
    """Handle one delivery. Invalid messages are dead-lettered rather than requeued.

    M0 only logs; M6 writes a notification row and acks after the commit.
    """
    try:
        payload = parse_message(body)
    except InvalidMessageError as exc:
        logger.warning("Rejecting message %s: %s", method.delivery_tag, exc)
        channel.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
        return

    logger.info("Received %s message (tag %s)", payload["type"], method.delivery_tag)
    channel.basic_ack(delivery_tag=method.delivery_tag)
