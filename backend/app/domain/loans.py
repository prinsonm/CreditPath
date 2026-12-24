"""Loan cost comparison at illustrative, score-based interest rates."""

from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal

from app.domain import config


class UnknownLoanTypeError(ValueError):
    pass


@dataclass(frozen=True)
class LoanQuote:
    score: int
    annual_rate_percent: Decimal
    emi_paise: int
    total_interest_paise: int
    total_paid_paise: int


@dataclass(frozen=True)
class LoanComparison:
    loan_type: str
    principal_paise: int
    tenure_months: int
    current: LoanQuote
    projected: LoanQuote
    emi_saved_paise: int
    interest_saved_paise: int
    rates_are_indicative: bool = True


def rate_for(loan_type: str, score: int) -> Decimal:
    tiers = config.RATE_TIERS.get(loan_type)
    if tiers is None:
        raise UnknownLoanTypeError(loan_type)
    return next(rate for minimum, rate in tiers if score >= minimum)


def emi_paise(principal_paise: int, annual_rate_percent: Decimal, months: int) -> int:
    principal = Decimal(principal_paise)
    r = annual_rate_percent / Decimal(1200)
    if r == 0:
        emi = principal / months
    else:
        growth = (1 + r) ** months
        emi = principal * r * growth / (growth - 1)
    return int(emi.quantize(Decimal(1), rounding=ROUND_HALF_UP))


def quote(loan_type: str, principal_paise: int, months: int, score: int) -> LoanQuote:
    rate = rate_for(loan_type, score)
    emi = emi_paise(principal_paise, rate, months)
    total = emi * months
    return LoanQuote(score, rate, emi, total - principal_paise, total)


def compare(
    loan_type: str, principal_paise: int, months: int, current_score: int, projected_score: int
) -> LoanComparison:
    current = quote(loan_type, principal_paise, months, current_score)
    projected = quote(loan_type, principal_paise, months, projected_score)
    return LoanComparison(
        loan_type=loan_type,
        principal_paise=principal_paise,
        tenure_months=months,
        current=current,
        projected=projected,
        emi_saved_paise=current.emi_paise - projected.emi_paise,
        interest_saved_paise=current.total_interest_paise - projected.total_interest_paise,
    )
