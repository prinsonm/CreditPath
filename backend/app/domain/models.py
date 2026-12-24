from dataclasses import dataclass
from datetime import date
from enum import StrEnum


class AccountKind(StrEnum):
    CREDIT_CARD = "credit_card"
    SECURED_CARD = "secured_card"
    PERSONAL_LOAN = "personal_loan"
    HOME_LOAN = "home_loan"
    AUTO_LOAN = "auto_loan"
    GOLD_LOAN = "gold_loan"


CARD_KINDS = frozenset({AccountKind.CREDIT_CARD, AccountKind.SECURED_CARD})
SECURED_LOAN_KINDS = frozenset(
    {AccountKind.HOME_LOAN, AccountKind.AUTO_LOAN, AccountKind.GOLD_LOAN}
)

KIND_LABELS: dict[AccountKind, str] = {
    AccountKind.CREDIT_CARD: "credit card",
    AccountKind.SECURED_CARD: "secured credit card",
    AccountKind.PERSONAL_LOAN: "personal loan",
    AccountKind.HOME_LOAN: "home loan",
    AccountKind.AUTO_LOAN: "car loan",
    AccountKind.GOLD_LOAN: "gold loan",
}


@dataclass(frozen=True)
class Account:
    id: str
    kind: AccountKind
    lender: str
    opened_on: date
    # Credit limit for cards, sanctioned amount for loans.
    limit_paise: int
    balance_paise: int
    closed_on: date | None = None

    @property
    def is_card(self) -> bool:
        return self.kind in CARD_KINDS

    @property
    def name(self) -> str:
        return f"{self.lender} {KIND_LABELS[self.kind]}"

    def is_open(self, as_of: date) -> bool:
        return self.closed_on is None or self.closed_on > as_of


@dataclass(frozen=True)
class LatePayment:
    account_id: str
    month: date
    days_past_due: int


@dataclass(frozen=True)
class Enquiry:
    on: date
    product: AccountKind


@dataclass(frozen=True)
class CreditProfile:
    accounts: tuple[Account, ...]
    late_payments: tuple[LatePayment, ...] = ()
    enquiries: tuple[Enquiry, ...] = ()

    def account(self, account_id: str) -> Account | None:
        return next((a for a in self.accounts if a.id == account_id), None)
