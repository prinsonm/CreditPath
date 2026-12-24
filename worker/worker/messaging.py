from typing import Any

from worker.settings import Settings


def dead_letter_queue(settings: Settings) -> str:
    return f"{settings.reminders_queue}.dlq"


def declare_topology(channel: Any, settings: Settings) -> None:
    """Declare exchanges and queues. Idempotent, so the worker and API can both call it.

    Messages rejected without requeue go to the dead-letter exchange and land in
    `<queue>.dlq` for inspection instead of being lost or retried forever.
    """
    queue = settings.reminders_queue
    dlq = dead_letter_queue(settings)

    channel.exchange_declare(exchange=settings.exchange, exchange_type="direct", durable=True)
    channel.exchange_declare(
        exchange=settings.dead_letter_exchange, exchange_type="direct", durable=True
    )

    channel.queue_declare(queue=dlq, durable=True)
    channel.queue_bind(queue=dlq, exchange=settings.dead_letter_exchange, routing_key=queue)

    channel.queue_declare(
        queue=queue,
        durable=True,
        arguments={
            "x-dead-letter-exchange": settings.dead_letter_exchange,
            "x-dead-letter-routing-key": queue,
        },
    )
    channel.queue_bind(queue=queue, exchange=settings.exchange, routing_key=queue)
