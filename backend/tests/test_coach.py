from datetime import date

from app.domain.action_plan import build_action_plan
from app.domain.coach import DISCLAIMER, answer
from app.services.personas import load_profile

TODAY = date(2026, 12, 24)


def plan_for(persona: str):  # type: ignore[no-untyped-def]
    return build_action_plan(load_profile(persona, TODAY), TODAY)


def test_why_names_the_weakest_factor_with_real_numbers() -> None:
    plan = plan_for("amit")
    reply = answer("Why is my score low?", plan).reply

    assert str(plan.current.score) in reply
    assert "payment history" in reply
    assert DISCLAIMER in reply


def test_what_first_returns_the_top_action() -> None:
    plan = plan_for("rahul")
    reply = answer("What should I do first?", plan).reply

    assert plan.actions[0].title in reply


def test_topic_question_uses_own_data() -> None:
    reply = answer("Should I apply for a new card?", plan_for("sneha")).reply
    assert "Hard enquiries" in reply


def test_off_topic_gets_guidance() -> None:
    reply = answer("Which stock should I buy?", plan_for("priya")).reply
    assert "Try:" in reply
