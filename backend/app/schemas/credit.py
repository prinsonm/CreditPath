from typing import Annotated, Literal

from pydantic import BaseModel, Field

from app.domain.models import AccountKind


class PayDownCardIn(BaseModel):
    type: Literal["pay_down_card"]
    account_id: str
    amount_paise: int = Field(gt=0, le=10_000_000_000)


class NewEnquiryIn(BaseModel):
    type: Literal["new_enquiry"]
    product: AccountKind


class MissPaymentIn(BaseModel):
    type: Literal["miss_payment"]
    account_id: str
    days_past_due: int = Field(default=30, ge=1, le=180)


ChangeIn = Annotated[PayDownCardIn | NewEnquiryIn | MissPaymentIn, Field(discriminator="type")]


class SimulationRequest(BaseModel):
    changes: list[ChangeIn] = Field(min_length=1, max_length=10)
    months_ahead: int = Field(default=0, ge=0, le=36)


class LoanSavingsRequest(BaseModel):
    loan_type: Literal["personal_loan", "home_loan", "auto_loan"]
    principal_paise: int = Field(gt=0, le=100_000_000_000)
    tenure_months: int = Field(ge=6, le=360)


class AccountOut(BaseModel):
    id: str
    name: str
    kind: AccountKind
    lender: str
    limit_paise: int
    balance_paise: int
    utilisation: float | None
    age_months: int


class ProfileOut(BaseModel):
    persona_id: str
    accounts: list[AccountOut]
    late_payment_count: int
    enquiry_count_12m: int


class CoachRequest(BaseModel):
    message: str = Field(min_length=1, max_length=500)


class ErrorBody(BaseModel):
    code: str
    message: str


class ErrorResponse(BaseModel):
    error: ErrorBody
