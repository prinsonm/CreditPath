"""Explainable credit score ESTIMATE. Not the CIBIL algorithm.

score = 300 + sum of factor points, where each factor earns weight × 600 × value (value 0..1).
"""

from dataclasses import dataclass
from datetime import date

from app.domain import config
from app.domain.dates import format_months, months_between
from app.domain.models import (
    KIND_LABELS,
    SECURED_LOAN_KINDS,
    Account,
    AccountKind,
    CreditProfile,
)
from app.domain.money import format_inr


@dataclass(frozen=True)
class FactorResult:
    key: str
    label: str
    weight: float
    value: float
    points: int
    max_points: int
    rating: str
    summary: str
    tip: str


@dataclass(frozen=True)
class ScoreResult:
    score: int
    band: str
    factors: tuple[FactorResult, ...]
    model_version: str
    is_estimate: bool = True

    def factor(self, key: str) -> FactorResult:
        return next(f for f in self.factors if f.key == key)


@dataclass(frozen=True)
class CardUsage:
    account: Account
    utilisation: float


def card_usage(profile: CreditProfile, as_of: date) -> list[CardUsage]:
    return [
        CardUsage(a, a.balance_paise / a.limit_paise)
        for a in profile.accounts
        if a.is_card and a.is_open(as_of) and a.limit_paise > 0
    ]


def overall_utilisation(usages: list[CardUsage]) -> float:
    limit = sum(u.account.limit_paise for u in usages)
    return sum(u.account.balance_paise for u in usages) / limit if limit else 0.0


def band_for(score: int) -> str:
    if score >= 800:
        return "Excellent"
    if score >= 750:
        return "Very good"
    if score >= 700:
        return "Good"
    if score >= 650:
        return "Fair"
    return "Needs work"


def _rating(value: float) -> str:
    if value >= 0.85:
        return "Excellent"
    if value >= 0.7:
        return "Good"
    if value >= 0.5:
        return "Fair"
    return "Poor"


def _lookup(table: tuple[tuple[int, float], ...], key: int) -> float:
    return next((weight for threshold, weight in table if key >= threshold), 0.0)


def _recency(months_ago: int) -> float:
    return next((w for limit, w in config.LATE_RECENCY if months_ago <= limit), 0.0)


def _payment_history(profile: CreditProfile, as_of: date) -> tuple[float, str, str]:
    if not profile.accounts:
        return 0.3, "No repayment history yet.", "Your first account starts your track record."
    counted = [
        (lp, months_between(lp.month, as_of))
        for lp in profile.late_payments
        if lp.days_past_due > 0 and _recency(months_between(lp.month, as_of)) > 0
    ]
    if not counted:
        return (
            1.0,
            f"No late payments in the last 3 years across your {len(profile.accounts)} account(s).",
            "Keep it up: auto-pay at least the minimum due on every card and EMI.",
        )
    penalty = sum(
        _lookup(config.LATE_SEVERITY, lp.days_past_due) * _recency(age) for lp, age in counted
    )
    latest, latest_age = min(counted, key=lambda item: item[1])
    when = "this month" if latest_age == 0 else f"{latest_age} month(s) ago"
    return (
        max(0.0, 1 - config.LATE_PENALTY_PER_UNIT * penalty),
        f"{len(counted)} late payment(s) in the last 3 years. The most recent was {when}, "
        f"{latest.days_past_due} days late.",
        "Late payments fade as they age. Every on-time month from now helps.",
    )


def _utilisation_value(u: float) -> float:
    if u <= 0.10:
        return 1.0
    if u <= 0.30:
        return 1.0 - (u - 0.10) * 1.0
    if u <= 0.50:
        return 0.8 - (u - 0.30) * 1.5
    if u <= 0.75:
        return 0.5 - (u - 0.50) * 1.2
    return max(0.0, 0.2 - (u - 0.75) * 0.8)


def _utilisation(profile: CreditProfile, as_of: date) -> tuple[float, str, str]:
    usages = card_usage(profile, as_of)
    if not usages:
        # Some credit history with no cards is neutral; no history at all earns nothing.
        value = 0.6 if profile.accounts else 0.0
        return value, "You have no open credit cards.", "A card used lightly can strengthen this."
    overall = overall_utilisation(usages)
    worst = max(usages, key=lambda u: u.utilisation)
    share = config.UTILISATION_OVERALL_SHARE
    effective = share * overall + (1 - share) * worst.utilisation
    limit = sum(u.account.limit_paise for u in usages)
    summary = f"You're using {overall:.0%} of your {format_inr(limit)} total card limit"
    if len(usages) > 1:
        summary += f" (highest: {worst.account.name} at {worst.utilisation:.0%})"
    return (
        _utilisation_value(effective),
        summary + ".",
        "Under 30% on every card is good; under 10% is best.",
    )


def _credit_age(profile: CreditProfile, as_of: date) -> tuple[float, str, str]:
    if not profile.accounts:
        return 0.0, "No credit history yet.", "Your history starts with your first account."
    ages = [months_between(a.opened_on, as_of) for a in profile.accounts]
    average = sum(ages) / len(ages)
    oldest = max(ages)
    value = 0.6 * min(1.0, average / config.AGE_FULL_AVERAGE_MONTHS) + 0.4 * min(
        1.0, oldest / config.AGE_FULL_OLDEST_MONTHS
    )
    return (
        value,
        f"Your accounts are {format_months(round(average))} old on average; "
        f"the oldest is {format_months(oldest)}.",
        "Keep your oldest cards open. This factor improves with time.",
    )


def _credit_mix(profile: CreditProfile, as_of: date) -> tuple[float, str, str]:
    open_kinds = {a.kind for a in profile.accounts if a.is_open(as_of)}
    has_card = any(k in {AccountKind.CREDIT_CARD, AccountKind.SECURED_CARD} for k in open_kinds)
    has_secured = bool(open_kinds & SECURED_LOAN_KINDS)
    has_unsecured_loan = AccountKind.PERSONAL_LOAN in open_kinds
    if has_secured and (has_card or has_unsecured_loan):
        value = 1.0
    elif has_card and has_unsecured_loan:
        value = 0.75
    elif has_secured:
        value = 0.7
    elif has_card:
        value = 0.55
    elif has_unsecured_loan:
        value = 0.5
    else:
        value = 0.0
    kinds = ", ".join(sorted(KIND_LABELS[k] for k in open_kinds)) or "no open accounts"
    return (
        value,
        f"You have: {kinds}.",
        "A mix of cards and secured loans (home, car, gold) scores best. "
        "Never borrow just to improve this.",
    )


def _enquiries(profile: CreditProfile, as_of: date) -> tuple[float, str, str]:
    ages = [(as_of - e.on).days for e in profile.enquiries]
    recent = sum(1 for d in ages if 0 <= d <= 182)
    older = sum(1 for d in ages if 182 < d <= 365)
    weighted = recent + 0.5 * older
    return (
        max(0.0, 1 - config.ENQUIRY_PENALTY_PER_UNIT * weighted),
        f"{recent + older} credit application(s) in the last 12 months ({recent} in the last 6).",
        "Each application is a hard enquiry. Space them out and compare offers "
        "with soft-check tools first.",
    )


_FACTORS = (
    ("payment_history", "Payment history", _payment_history),
    ("utilisation", "Credit utilisation", _utilisation),
    ("credit_age", "Credit age", _credit_age),
    ("credit_mix", "Credit mix", _credit_mix),
    ("enquiries", "Hard enquiries", _enquiries),
)


def score(profile: CreditProfile, as_of: date) -> ScoreResult:
    factors: list[FactorResult] = []
    for key, label, compute in _FACTORS:
        value, summary, tip = compute(profile, as_of)
        value = min(1.0, max(0.0, value))
        weight = config.WEIGHTS[key]
        max_points = round(weight * config.SCORE_RANGE)
        factors.append(
            FactorResult(
                key=key,
                label=label,
                weight=weight,
                value=round(value, 3),
                points=round(max_points * value),
                max_points=max_points,
                rating=_rating(value),
                summary=summary,
                tip=tip,
            )
        )
    total = config.SCORE_MIN + sum(f.points for f in factors)
    total = min(config.SCORE_MAX, max(config.SCORE_MIN, total))
    return ScoreResult(
        score=total,
        band=band_for(total),
        factors=tuple(factors),
        model_version=config.MODEL_VERSION,
    )
