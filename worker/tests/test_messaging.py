from types import SimpleNamespace
from typing import Any

import pytest

from worker.consumer import InvalidMessageError, on_message, parse_message
from worker.messaging import declare_topology
from worker.settings import Settings


class FakeChannel:
    def __init__(self) -> None:
        self.calls: list[tuple[str, dict[str, Any]]] = []

    def __getattr__(self, name: str) -> Any:
        def record(**kwargs: Any) -> None:
            self.calls.append((name, kwargs))

        return record


def test_reminders_queue_dead_letters_to_its_dlq() -> None:
    channel = FakeChannel()

    declare_topology(channel, Settings())

    declares = {kw["queue"]: kw for name, kw in channel.calls if name == "queue_declare"}
    assert declares["reminders"]["arguments"] == {
        "x-dead-letter-exchange": "creditpath.dlx",
        "x-dead-letter-routing-key": "reminders",
    }
    assert (
        "queue_bind",
        {"queue": "reminders.dlq", "exchange": "creditpath.dlx", "routing_key": "reminders"},
    ) in channel.calls
    assert all(kw["durable"] for kw in declares.values())


def test_valid_message_is_acked() -> None:
    channel = FakeChannel()

    on_message(channel, SimpleNamespace(delivery_tag=7), None, b'{"type": "ping"}')

    assert channel.calls == [("basic_ack", {"delivery_tag": 7})]


@pytest.mark.parametrize("body", [b"not json", b"[1, 2]", b'{"no_type": true}', b"\xff"])
def test_invalid_message_is_dead_lettered_not_requeued(body: bytes) -> None:
    channel = FakeChannel()

    on_message(channel, SimpleNamespace(delivery_tag=3), None, body)

    assert channel.calls == [("basic_nack", {"delivery_tag": 3, "requeue": False})]


def test_parse_message_rejects_non_string_type() -> None:
    with pytest.raises(InvalidMessageError):
        parse_message(b'{"type": 1}')
