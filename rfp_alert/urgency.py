from __future__ import annotations

from datetime import date, timedelta
from typing import Optional

import holidays

from rfp_alert import config

_US_HOLIDAYS = holidays.US()


def is_urgent(due: Optional[date], today: Optional[date] = None) -> bool:
    if due is None:
        return False
    today = today or date.today()
    if due < today:
        return True
    # Due date on a weekend or a federal holiday, or the day immediately after a
    # federal holiday, is inherently urgent (per spec).
    if due.weekday() >= 5 or due in _US_HOLIDAYS:
        return True
    if (due - timedelta(days=1)) in _US_HOLIDAYS:
        return True
    return _business_days_between(today, due) <= config.URGENT_BUSINESS_DAYS


def _business_days_between(start: date, end: date) -> int:
    """Count business days from start (exclusive) to end (inclusive)."""
    days = 0
    cur = start
    while cur < end:
        cur += timedelta(days=1)
        if cur.weekday() < 5 and cur not in _US_HOLIDAYS:
            days += 1
    return days
