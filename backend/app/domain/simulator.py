"""What-if simulation: apply changes to a copy of the profile and re-score."""

from dataclasses import dataclass, replace
from datetime import date

from app.domain.dates import add_months
from app.domain.models import Account, AccountKind, CreditProfile, Enquiry, LatePayment
from app.domain.scoring import ScoreResult, score


class SimulationError(ValueError):
    pass


@dataclass(frozen=True)
class PayDownCard:
    account_id: str
    amount_paise: int


@dataclass(frozen=True)
class NewEnquiry:
    product: AccountKind


@dataclass(frozen=True)
class MissPayment:
    account_id: str
    days_past_due: int = 30


@dataclass(frozen=True)
class OpenAccount:
    """Open a new account; the application adds a hard enquiry."""

    account: Account


Change = PayDownCard | NewEnquiry | MissPayment | OpenAccount


@dataclass(frozen=True)
class FactorDelta:
    key: str
    label: str
    before: int
    after: int
    delta: int


@dataclass(frozen=True)
class SimulationResult:
    before: ScoreResult
    after: ScoreResult
    delta: int
    factor_deltas: tuple[FactorDelta, ...]
    months_ahead: int


def _require_account(profile: CreditProfile, account_id: str) -> Account:
    account = profile.account(account_id)
    if account is None:
        raise SimulationError(f"Unknown account '{account_id}'")
    return account


def apply_change(profile: CreditProfile, change: Change, as_of: date) -> CreditProfile:
    match change:
        case PayDownCard(account_id, amount):
            card = _require_account(profile, account_id)
            if not card.is_card:
                raise SimulationError("Only credit card balances can be paid down here")
            if amount <= 0:
                raise SimulationError("Payment amount must be positive")
            paid = replace(card, balance_paise=max(0, card.balance_paise - amount))
            accounts = tuple(paid if a.id == account_id else a for a in profile.accounts)
            return replace(profile, accounts=accounts)
        case NewEnquiry(product):
            return replace(profile, enquiries=(*profile.enquiries, Enquiry(as_of, product)))
        case MissPayment(account_id, days_past_due):
            _require_account(profile, account_id)
            late = LatePayment(account_id, as_of, days_past_due)
            return replace(profile, late_payments=(*profile.late_payments, late))
        case OpenAccount(account):
            return replace(
                profile,
                accounts=(*profile.accounts, account),
                enquiries=(*profile.enquiries, Enquiry(as_of, account.kind)),
            )


def apply_changes(profile: CreditProfile, changes: list[Change], as_of: date) -> CreditProfile:
    for change in changes:
        profile = apply_change(profile, change, as_of)
    return profile


def simulate(
    profile: CreditProfile, changes: list[Change], as_of: date, months_ahead: int = 0
) -> SimulationResult:
    """Score now vs after the changes, optionally `months_ahead` later (history ages)."""
    before = score(profile, as_of)
    after = score(apply_changes(profile, changes, as_of), add_months(as_of, months_ahead))
    deltas = tuple(
        FactorDelta(b.key, b.label, b.points, a.points, a.points - b.points)
        for b, a in zip(before.factors, after.factors, strict=True)
    )
    return SimulationResult(before, after, after.score - before.score, deltas, months_ahead)
