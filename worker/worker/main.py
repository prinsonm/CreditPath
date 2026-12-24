import logging
import signal
import time
from types import FrameType

import pika
from pika.exceptions import AMQPConnectionError, ConnectionClosedByBroker

from worker.consumer import on_message
from worker.messaging import declare_topology
from worker.settings import Settings, get_settings

logger = logging.getLogger("worker")


def _raise_exit(_signum: int, _frame: FrameType | None) -> None:
    raise SystemExit(0)


def consume_forever(settings: Settings) -> None:
    """Consume until stopped, reconnecting whenever the broker goes away."""
    params = pika.URLParameters(settings.rabbitmq_url)
    while True:
        try:
            connection = pika.BlockingConnection(params)
        except AMQPConnectionError:
            logger.warning(
                "RabbitMQ unavailable, retrying in %.0fs", settings.reconnect_delay_seconds
            )
            time.sleep(settings.reconnect_delay_seconds)
            continue

        try:
            channel = connection.channel()
            declare_topology(channel, settings)
            channel.basic_qos(prefetch_count=10)
            channel.basic_consume(queue=settings.reminders_queue, on_message_callback=on_message)
            logger.info("Connected; consuming from '%s'", settings.reminders_queue)
            channel.start_consuming()
        except (AMQPConnectionError, ConnectionClosedByBroker):
            logger.warning("Lost connection to RabbitMQ; reconnecting")
            time.sleep(settings.reconnect_delay_seconds)
        finally:
            if connection.is_open:
                connection.close()


def main() -> None:
    settings = get_settings()
    logging.basicConfig(
        level=settings.log_level.upper(),
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    # Docker sends SIGTERM on stop; exit cleanly so the connection closes.
    signal.signal(signal.SIGTERM, _raise_exit)
    try:
        consume_forever(settings)
    except (KeyboardInterrupt, SystemExit):
        logger.info("Worker stopped")


if __name__ == "__main__":
    main()
