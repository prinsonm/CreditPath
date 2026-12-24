from dataclasses import replace
from datetime import date
from decimal import Decimal

import pytest

from app.domain.action_plan import build_action_plan
from app.domain.loans import compare, emi_paise
from app.domain.models import Account, AccountKind, CreditProfile, LatePayment
from app.domain.money import format_inr, rupees
from app.domain.scoring import score
from app.domain.simulator import MissPayment, NewEnquiry, PayDownCard, SimulationError, simulate
from app.services.personas import list_personas, load_profile

TODAY = date(2026, 12, 24)
PERSONAS = [p.id for p in list_personas()]


def profile(persona: str) -> CreditProfile:
    return load_profile(persona, TODAY)


def weakest_factor(persona: str) -> str:
    result = score(profile(persona), TODAY)
    return max(result.factors, key=lambda f: f.max_points - f.points).key


@pytest.mark.parametrize(
    ("persona", "expected"),
    [
        ("rahul", "utilisation"),
        ("priya", "credit_age"),
        ("amit", "payment_history"),
        ("sneha", "enquiries"),
    ],
)
def test_each_persona_is_held_back_by_their_story(persona: str, expected: str) -> None:
    assert weakest_factor(persona) == expected


@pytest.mark.parametrize("persona", PERSONAS)
def test_score_is_in_range_and_equals_sum_of_factor_points(persona: str) -> None:
    result = score(profile(persona), TODAY)

    assert 300 <= result.score <= 900
    assert result.score == 300 + sum(f.points for f in result.factors)
    assert result.is_estimate


def test_bounds_for_empty_and_ideal_profiles() -> None:
    empty = score(CreditProfile(accounts=()), TODAY)
    ideal_accounts = (
        Account("c", AccountKind.CREDIT_CARD, "X", date(2010, 1, 1), rupees(100_000), 0),
        Account("h", AccountKind.HOME_LOAN, "Y", date(2012, 1, 1), rupees(1), rupees(1)),
    )
    ideal = score(CreditProfile(ideal_accounts), TODAY)

    assert 300 <= empty.score < 500
    assert ideal.score == 900


def test_zero_limit_card_is_ignored_not_divided_by() -> None:
    card = Account("c", AccountKind.CREDIT_CARD, "X", date(2020, 1, 1), 0, 0)
    assert 300 <= score(CreditProfile((card,)), TODAY).score <= 900


@pytest.mark.parametrize("persona", PERSONAS)
def test_paying_down_a_card_never_lowers_the_score(persona: str) -> None:
    p = profile(persona)
    card = next(a for a in p.accounts if a.is_card)

    result = simulate(p, [PayDownCard(card.id, card.balance_paise)], TODAY)

    assert result.delta >= 0


@pytest.mark.parametrize("persona", PERSONAS)
def test_missed_payment_and_new_enquiry_lower_the_score(persona: str) -> None:
    p = profile(persona)
    account = p.accounts[0]

    assert simulate(p, [MissPayment(account.id, 30)], TODAY).delta < 0
    # Sneha's enquiry factor is already at zero, so it cannot fall further.
    assert simulate(p, [NewEnquiry(AccountKind.PERSONAL_LOAN)], TODAY).delta <= 0
    if score(p, TODAY).factor("enquiries").value > 0:
        assert simulate(p, [NewEnquiry(AccountKind.PERSONAL_LOAN)], TODAY).delta < 0


def test_unknown_account_is_rejected() -> None:
    with pytest.raises(SimulationError):
        simulate(profile("rahul"), [PayDownCard("nope", 100)], TODAY)


def test_late_payments_fade_with_time() -> None:
    p = profile("amit")
    assert simulate(p, [], TODAY, months_ahead=24).delta > 0


@pytest.mark.parametrize("persona", PERSONAS)
def test_action_plan_is_ranked_and_positive(persona: str) -> None:
    plan = build_action_plan(profile(persona), TODAY)

    assert 1 <= len(plan.actions) <= 5
    points = [a.points for a in plan.actions]
    assert points == sorted(points, reverse=True)
    assert all(a.points_low <= a.points <= a.points_high for a in plan.actions)
    assert plan.projected.score >= plan.current.score


def test_rahul_plan_leads_with_exact_paydown_amount() -> None:
    plan = build_action_plan(profile("rahul"), TODAY)
    paydown = next(a for a in plan.actions if a.id == "paydown_30")

    # 30% of ₹1,50,000 is ₹45,000 and of ₹1,00,000 is ₹30,000: pay 83,000 + 42,000.
    assert paydown.amount_paise == rupees(125_000)
    assert plan.actions[0].id.startswith("paydown")


def test_emi_matches_hand_calculation() -> None:
    # ₹1,00,000 at 12% for 12 months: EMI ₹8,884.88.
    assert emi_paise(rupees(100_000), Decimal("12"), 12) == 888_488


def test_better_score_saves_interest() -> None:
    result = compare("personal_loan", rupees(500_000), 36, 680, 760)

    assert result.current.annual_rate_percent == Decimal("17.50")
    assert result.projected.annual_rate_percent == Decimal("12.00")
    assert result.interest_saved_paise > 0
    assert result.emi_saved_paise > 0


def test_format_inr_uses_indian_grouping() -> None:
    assert format_inr(rupees(150_000)) == "₹1,50,000"
    assert format_inr(rupees(12_345_678)) == "₹1,23,45,678"
    assert format_inr(rupees(999)) == "₹999"


def test_closed_card_does_not_count_towards_utilisation() -> None:
    p = profile("rahul")
    closed = tuple(
        replace(a, closed_on=date(2026, 1, 1)) if a.id == "rahul-hdfc-cc" else a for a in p.accounts
    )
    before = score(p, TODAY).factor("utilisation").summary
    after = score(replace(p, accounts=closed), TODAY).factor("utilisation").summary
    assert before != after
    _ = LatePayment  # keep import list honest for future late-payment fixtures
