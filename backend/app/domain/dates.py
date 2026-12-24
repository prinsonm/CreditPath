import calendar
from datetime import date


def add_months(d: date, months: int) -> date:
    years, month_index = divmod(d.month - 1 + months, 12)
    year = d.year + years
    month = month_index + 1
    return date(year, month, min(d.day, calendar.monthrange(year, month)[1]))


def months_between(start: date, end: date) -> int:
    months = (end.year - start.year) * 12 + end.month - start.month
    if end.day < start.day:
        months -= 1
    return max(0, months)


def format_months(months: int) -> str:
    years, rest = divmod(months, 12)
    if years == 0:
        return f"{rest} mo"
    if rest == 0:
        return f"{years} yr"
    return f"{years} yr {rest} mo"
