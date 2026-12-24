"""Personalised action plan. Every impact is measured by the simulator, never hard-coded."""

from dataclasses import dataclass
from datetime import date

from app.domain.models import Account, AccountKind, CreditProfile
from app.domain.money import format_inr, rupees
from app.domain.scoring import ScoreResult, card_usage, overall_utilisation, score
from app.domain.simulator import Change, OpenAccount, PayDownCard, simulate

MAX_ACTIONS = 5


@dataclass(frozen=True)
class Action:
    id: str
    title: str
    why: str
    steps: tuple[str, ...]
    timeframe: str
    effort: str
    points: int
    points_low: int
    points_high: int
    amount_paise: int | None
    months_ahead: int
    in_projection: bool = True


@dataclass(frozen=True)
class ActionPlan:
    current: ScoreResult
    projected: ScoreResult
    projected_months: int
    actions: tuple[Action, ...]


@dataclass(frozen=True)
class _Candidate:
    id: str
    title: str
    why: str
    steps: tuple[str, ...]
    timeframe: str
    effort: str
    amount_paise: int | None
    months_ahead: int
    changes: tuple[Change, ...]
    in_projection: bool = True


def _paydown_candidate(
    profile: CreditProfile, as_of: date, target: float, stretch: bool
) -> _Candidate | None:
    payments: list[tuple[Account, float, int]] = []
    for usage in sorted(card_usage(profile, as_of), key=lambda u: -u.utilisation):
        amount = usage.account.balance_paise - int(target * usage.account.limit_paise)
        if amount > 0:
            # Round up to the next ₹100 so the card really lands under the target.
            amount = -(-amount // rupees(100)) * rupees(100)
            payments.append((usage.account, usage.utilisation, amount))
    if not payments:
        return None
    total = sum(amount for _, _, amount in payments)
    steps = tuple(
        f"Pay {format_inr(amount)} on your {card.name} (now {used:.0%} used)."
        for card, used, amount in payments
    ) + (
        "Pay before the statement date, not just the due date, so the lower balance is "
        "what gets reported.",
        "Hold off on new spending on these cards until the statement is generated.",
    )
    label = f"{target:.0%}"
    return _Candidate(
        id=f"paydown_{round(target * 100)}",
        title=f"Pay {format_inr(total)} to bring each card under {label} usage",
        why=(
            "Going further than 30% pays off if you can afford it."
            if stretch
            else "Card utilisation is 30% of your score, and it is the fastest factor to fix."
        ),
        steps=steps,
        timeframe="30–45 days (after your next statement)",
        effort="Medium" if total > rupees(50_000) else "Low",
        amount_paise=total,
        months_ahead=0,
        changes=tuple(PayDownCard(card.id, amount) for card, _, amount in payments),
        in_projection=not stretch,
    )


def _candidates(profile: CreditProfile, as_of: date, current: ScoreResult) -> list[_Candidate]:
    candidates: list[_Candidate] = []
    usages = card_usage(profile, as_of)
    worst = max((u.utilisation for u in usages), default=0.0)

    if worst > 0.30:
        for target, stretch in ((0.30, False), (0.10, True)):
            candidate = _paydown_candidate(profile, as_of, target, stretch)
            if candidate:
                candidates.append(candidate)
    elif overall_utilisation(usages) > 0.10:
        candidate = _paydown_candidate(profile, as_of, 0.10, stretch=False)
        if candidate:
            candidates.append(candidate)

    has_late = current.factor("payment_history").value < 1.0
    candidates.append(
        _Candidate(
            id="on_time_12m",
            title="Pay every bill on time for the next 12 months",
            why=(
                "Payment history is 35% of your score. Your late payments lose weight "
                "as they age, but only if no new ones appear."
                if has_late
                else "A longer record of on-time payments and older accounts both lift your score."
            ),
            steps=(
                "Turn on auto-pay for at least the minimum due on every card.",
                "Set up e-mandates (NACH) for every EMI.",
                "Keep one month of EMIs as a buffer in the account they are paid from.",
                "Set a reminder 3 days before each due date.",
            ),
            timeframe="6–12 months",
            effort="Low",
            amount_paise=None,
            months_ahead=12,
            changes=(),
        )
    )

    if current.factor("enquiries").value < 0.8:
        candidates.append(
            _Candidate(
                id="pause_applications_6m",
                title="Pause all new loan and card applications for 6 months",
                why="Several recent applications make you look credit-hungry to lenders.",
                steps=(
                    "Do not apply for new cards, loans or BNPL limits for 6 months.",
                    "Ignore 'pre-approved' offers that need a full application.",
                    "When you do need credit, compare offers with soft checks and "
                    "apply to only one lender.",
                ),
                timeframe="3–6 months",
                effort="Low",
                amount_paise=None,
                months_ahead=6,
                changes=(),
            )
        )

    thin_file = len(profile.accounts) <= 2
    if thin_file and current.factor("credit_mix").value < 1.0:
        limit = rupees(50_000)
        card = Account(
            id="new_secured_card",
            kind=AccountKind.SECURED_CARD,
            lender="FD-backed",
            opened_on=as_of,
            limit_paise=limit,
            balance_paise=0,
        )
        candidates.append(
            _Candidate(
                id="secured_card",
                title=f"Add an FD-backed secured credit card ({format_inr(limit)} limit)",
                why="More available credit lowers utilisation and builds a thin file safely.",
                steps=(
                    f"Open a fixed deposit of about {format_inr(limit)} with your bank.",
                    "Apply for a card against it (one application only).",
                    "Use it for one small bill a month and pay it in full.",
                ),
                timeframe="1–3 months",
                effort="Medium",
                amount_paise=limit,
                months_ahead=3,
                changes=(OpenAccount(card),),
            )
        )
    return candidates


def build_action_plan(profile: CreditProfile, as_of: date) -> ActionPlan:
    current = score(profile, as_of)
    actions: list[Action] = []
    changes_by_id: dict[str, tuple[Change, ...]] = {}
    for c in _candidates(profile, as_of, current):
        changes_by_id[c.id] = c.changes
        result = simulate(profile, list(c.changes), as_of, c.months_ahead)
        if result.delta <= 0:
            continue
        actions.append(
            Action(
                id=c.id,
                title=c.title,
                why=c.why,
                steps=c.steps,
                timeframe=c.timeframe,
                effort=c.effort,
                points=result.delta,
                points_low=max(1, round(result.delta * 0.75)),
                points_high=round(result.delta * 1.25),
                amount_paise=c.amount_paise,
                months_ahead=c.months_ahead,
                in_projection=c.in_projection,
            )
        )
    actions.sort(key=lambda a: -a.points)
    actions = actions[:MAX_ACTIONS]

    # Simulate the projected actions together: impacts do not simply add up.
    included = [a for a in actions if a.in_projection]
    horizon = max((a.months_ahead for a in included), default=0)
    changes = [change for a in included for change in changes_by_id[a.id]]
    projected = simulate(profile, changes, as_of, horizon).after if included else current
    return ActionPlan(current, projected, horizon, tuple(actions))
