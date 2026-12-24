import logging

import pika
from pika.exceptions import AMQPError, ChannelClosedByBroker
from sqlalchemy import Engine, text
from sqlalchemy.exc import SQLAlchemyError

from app.schemas.health import DependencyStatus

logger = logging.getLogger(__name__)


def check_database(engine: Engine) -> DependencyStatus:
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
    except SQLAlchemyError as exc:
        logger.warning("Database health check failed: %s", type(exc).__name__)
        return DependencyStatus(ok=False, detail="unreachable")
    return DependencyStatus(ok=True, detail="connected")


def check_broker_and_worker(url: str, queue: str) -> tuple[DependencyStatus, DependencyStatus]:
    """Check RabbitMQ, and infer the worker's state from the consumers on its queue."""
    params = pika.URLParameters(url)
    params.connection_attempts = 1
    params.socket_timeout = 2
    params.blocked_connection_timeout = 2
    try:
        connection = pika.BlockingConnection(params)
    except AMQPError as exc:
        logger.warning("Broker health check failed: %s", type(exc).__name__)
        unknown = DependencyStatus(ok=False, detail="unknown, broker unreachable")
        return DependencyStatus(ok=False, detail="unreachable"), unknown

    broker = DependencyStatus(ok=True, detail="connected")
    try:
        channel = connection.channel()
        frame = channel.queue_declare(queue=queue, passive=True)
        consumers = frame.method.consumer_count or 0
    except ChannelClosedByBroker:
        # Passive declare fails when the worker has never declared the queue.
        return broker, DependencyStatus(ok=False, detail=f"queue '{queue}' not declared")
    finally:
        if connection.is_open:
            connection.close()

    if consumers == 0:
        return broker, DependencyStatus(ok=False, detail="no consumers")
    return broker, DependencyStatus(ok=True, detail=f"{consumers} consumer(s)")
