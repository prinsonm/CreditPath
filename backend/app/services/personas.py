"""Fictional demo personas read from JSON.

Dates are stored as offsets from today, so the demo never goes stale.
"""

import json
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from functools import lru_cache
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

from app.domain.dates import add_months
from app.domain.models import Account, AccountKind, CreditProfile, Enquiry, LatePayment
from app.domain.money import rupees

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "personas.json"


class PersonaNotFoundError(LookupError):
    pass


@dataclass(frozen=True)
class Persona:
    id: str
    name: str
    age: int
    city: str
    tagline: str


def today_ist() -> date:
    return datetime.now(ZoneInfo("Asia/Kolkata")).date()


@lru_cache
def _raw() -> tuple[dict[str, Any], ...]:
    return tuple(json.loads(DATA_FILE.read_text(encoding="utf-8")))


def _find(persona_id: str) -> dict[str, Any]:
    for raw in _raw():
        if raw["id"] == persona_id:
            return raw
    raise PersonaNotFoundError(persona_id)


def list_personas() -> list[Persona]:
    return [Persona(r["id"], r["name"], r["age"], r["city"], r["tagline"]) for r in _raw()]


def get_persona(persona_id: str) -> Persona:
    r = _find(persona_id)
    return Persona(r["id"], r["name"], r["age"], r["city"], r["tagline"])


def load_profile(persona_id: str, today: date) -> CreditProfile:
    raw = _find(persona_id)
    accounts = tuple(
        Account(
            id=a["id"],
            kind=AccountKind(a["kind"]),
            lender=a["lender"],
            opened_on=add_months(today, -a["opened_months_ago"]),
            limit_paise=rupees(a["limit_inr"]),
            balance_paise=rupees(a["balance_inr"]),
        )
        for a in raw["accounts"]
    )
    late = tuple(
        LatePayment(lp["account_id"], add_months(today, -lp["months_ago"]), lp["days_past_due"])
        for lp in raw["late_payments"]
    )
    enquiries = tuple(
        Enquiry(today - timedelta(days=e["days_ago"]), AccountKind(e["product"]))
        for e in raw["enquiries"]
    )
    return CreditProfile(accounts, late, enquiries)
