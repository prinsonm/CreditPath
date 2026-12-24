"""Model assumptions. Every number here is ours, chosen to be plausible and explainable."""

from decimal import Decimal

MODEL_VERSION = "0.1.0"
SCORE_MIN = 300
SCORE_MAX = 900
SCORE_RANGE = SCORE_MAX - SCORE_MIN

# Roughly mirrors how bureaus publicly describe factor importance; not CIBIL's real weights.
WEIGHTS: dict[str, float] = {
    "payment_history": 0.35,
    "utilisation": 0.30,
    "credit_age": 0.15,
    "credit_mix": 0.10,
    "enquiries": 0.10,
}

# Overall-vs-worst-card blend: lenders look at both total usage and any maxed-out card.
UTILISATION_OVERALL_SHARE = 0.7

# Late payment severity by days past due, and how much a late payment still counts by age.
LATE_SEVERITY: tuple[tuple[int, float], ...] = ((90, 1.0), (60, 0.85), (30, 0.7), (1, 0.4))
LATE_RECENCY: tuple[tuple[int, float], ...] = ((6, 1.0), (12, 0.8), (24, 0.5), (36, 0.25))
LATE_PENALTY_PER_UNIT = 0.35

# Enquiries: full weight in the last 6 months, half weight 6-12 months ago, then ignored.
ENQUIRY_PENALTY_PER_UNIT = 0.2

# Credit age reaches full marks at a 7-year average and a 10-year oldest account.
AGE_FULL_AVERAGE_MONTHS = 84
AGE_FULL_OLDEST_MONTHS = 120

# Illustrative annual interest rates (percent) by minimum score. Not lender offers.
RATE_TIERS: dict[str, tuple[tuple[int, Decimal], ...]] = {
    "personal_loan": (
        (800, Decimal("10.50")),
        (750, Decimal("12.00")),
        (700, Decimal("14.50")),
        (650, Decimal("17.50")),
        (0, Decimal("21.00")),
    ),
    "home_loan": (
        (800, Decimal("8.35")),
        (750, Decimal("8.60")),
        (700, Decimal("9.25")),
        (650, Decimal("10.25")),
        (0, Decimal("11.50")),
    ),
    "auto_loan": (
        (800, Decimal("8.75")),
        (750, Decimal("9.25")),
        (700, Decimal("10.50")),
        (650, Decimal("12.50")),
        (0, Decimal("15.00")),
    ),
}
