from datetime import timedelta

from fastapi import APIRouter

from app.domain import coach, loans
from app.domain.action_plan import ActionPlan, build_action_plan
from app.domain.coach import CoachReply
from app.domain.dates import months_between
from app.domain.loans import LoanComparison
from app.domain.scoring import ScoreResult, score
from app.domain.simulator import (
    Change,
    MissPayment,
    NewEnquiry,
    PayDownCard,
    SimulationResult,
    simulate,
)
from app.schemas.credit import (
    AccountOut,
    ChangeIn,
    CoachRequest,
    ErrorResponse,
    LoanSavingsRequest,
    MissPaymentIn,
    NewEnquiryIn,
    ProfileOut,
    SimulationRequest,
)
from app.services.personas import Persona, get_persona, list_personas, load_profile, today_ist

router = APIRouter(tags=["credit"], responses={404: {"model": ErrorResponse}})


@router.get("/personas")
def get_personas() -> list[Persona]:
    return list_personas()


@router.get("/personas/{persona_id}/profile")
def get_profile(persona_id: str) -> ProfileOut:
    get_persona(persona_id)
    today = today_ist()
    profile = load_profile(persona_id, today)
    return ProfileOut(
        persona_id=persona_id,
        accounts=[
            AccountOut(
                id=a.id,
                name=a.name,
                kind=a.kind,
                lender=a.lender,
                limit_paise=a.limit_paise,
                balance_paise=a.balance_paise,
                utilisation=a.balance_paise / a.limit_paise
                if a.is_card and a.limit_paise
                else None,
                age_months=months_between(a.opened_on, today),
            )
            for a in profile.accounts
        ],
        late_payment_count=len(profile.late_payments),
        enquiry_count_12m=sum(1 for e in profile.enquiries if today - e.on <= timedelta(days=365)),
    )


@router.get("/personas/{persona_id}/score")
def get_score(persona_id: str) -> ScoreResult:
    today = today_ist()
    return score(load_profile(persona_id, today), today)


@router.get("/personas/{persona_id}/action-plan")
def get_action_plan(persona_id: str) -> ActionPlan:
    today = today_ist()
    return build_action_plan(load_profile(persona_id, today), today)


def _to_change(change: ChangeIn) -> Change:
    if isinstance(change, NewEnquiryIn):
        return NewEnquiry(change.product)
    if isinstance(change, MissPaymentIn):
        return MissPayment(change.account_id, change.days_past_due)
    return PayDownCard(change.account_id, change.amount_paise)


@router.post("/personas/{persona_id}/simulations", responses={422: {"model": ErrorResponse}})
def post_simulation(persona_id: str, request: SimulationRequest) -> SimulationResult:
    today = today_ist()
    profile = load_profile(persona_id, today)
    return simulate(profile, [_to_change(c) for c in request.changes], today, request.months_ahead)


@router.post("/personas/{persona_id}/coach")
def post_coach(persona_id: str, request: CoachRequest) -> CoachReply:
    """Rule-based coach grounded in the persona's own score and plan (no LLM yet)."""
    today = today_ist()
    plan = build_action_plan(load_profile(persona_id, today), today)
    return coach.answer(request.message, plan)


@router.post("/personas/{persona_id}/loan-savings", responses={422: {"model": ErrorResponse}})
def post_loan_savings(persona_id: str, request: LoanSavingsRequest) -> LoanComparison:
    """Compare a new loan at today's estimated score vs the action plan's projected score."""
    today = today_ist()
    plan = build_action_plan(load_profile(persona_id, today), today)
    return loans.compare(
        request.loan_type,
        request.principal_paise,
        request.tenure_months,
        plan.current.score,
        plan.projected.score,
    )
