"""Rule-based credit coach. Answers only from the user's own score and action plan."""

from dataclasses import dataclass

from app.domain.action_plan import ActionPlan
from app.domain.money import format_inr

DISCLAIMER = "(Based on CreditPath's estimate, not your real CIBIL score.)"

_TOPICS: tuple[tuple[str, tuple[str, ...]], ...] = (
    # Enquiries first: "apply for a new card" is about applications, not card usage.
    ("enquiries", ("enquir", "inquir", "apply", "application", "new loan", "new card")),
    ("utilisation", ("card", "utilis", "utiliz", "limit", "balance", "pay down", "paydown")),
    ("payment_history", ("late", "miss", "emi", "due", "on time", "payment")),
    ("credit_age", ("age", "old", "history", "close")),
    ("credit_mix", ("mix", "secured", "gold loan", "home loan")),
)


@dataclass(frozen=True)
class CoachReply:
    reply: str
    source: str = "rule_based"


def _topic(message: str) -> str | None:
    text = message.lower()
    if any(word in text for word in ("improve", "increase", "boost", "what should", "first")):
        return "plan"
    if any(word in text for word in ("why", "low", "explain", "score")):
        return "why"
    return next((key for key, words in _TOPICS if any(w in text for w in words)), None)


def answer(message: str, plan: ActionPlan) -> CoachReply:
    current = plan.current
    topic = _topic(message)

    if topic == "plan":
        if not plan.actions:
            text = "Your profile is already strong. Keep paying on time and using cards lightly."
        else:
            top = plan.actions[0]
            text = (
                f"Your best first step: {top.title}. That's worth about "
                f"+{top.points_low} to +{top.points_high} points within {top.timeframe}. "
                f"Following the whole plan could take you from {current.score} to about "
                f"{plan.projected.score}."
            )
    elif topic == "why":
        weakest = max(current.factors, key=lambda f: f.max_points - f.points)
        text = (
            f"Your estimated score is {current.score} ({current.band}). The factor costing you "
            f"the most is {weakest.label.lower()} ({weakest.points}/{weakest.max_points} points): "
            f"{weakest.summary} {weakest.tip}"
        )
    elif topic is not None:
        factor = current.factor(topic)
        related = next((a for a in plan.actions if _matches(a.id, topic)), None)
        text = f"{factor.label}: {factor.points}/{factor.max_points} points. {factor.summary} "
        text += factor.tip
        if related:
            amount = f" ({format_inr(related.amount_paise)})" if related.amount_paise else ""
            text += f" Suggested action: {related.title}{amount}."
    else:
        text = (
            "I can help with your credit score. Try: 'Why is my score low?', "
            "'What should I do first?', 'How do my cards affect my score?' or "
            "'Should I apply for a new loan?'. I can't advise on investments or guarantee "
            "approvals."
        )
        return CoachReply(text)
    return CoachReply(f"{text} {DISCLAIMER}")


def _matches(action_id: str, topic: str) -> bool:
    return {
        "utilisation": action_id.startswith("paydown"),
        "payment_history": action_id == "on_time_12m",
        "enquiries": action_id == "pause_applications_6m",
        "credit_mix": action_id == "secured_card",
        "credit_age": action_id == "on_time_12m",
    }[topic]
