from datetime import date

from rfp_alert.urgency import is_urgent

TODAY = date(2024, 7, 1)  # Monday


def test_due_3_business_days_out_is_urgent():
    # Thu Jul 4 is a holiday, so Mon Jul 8 is 3 biz days out (Tue, Wed, Mon).
    assert is_urgent(date(2024, 7, 8), today=TODAY) is True


def test_due_10_business_days_out_not_urgent():
    assert is_urgent(date(2024, 7, 17), today=TODAY) is False


def test_due_on_holiday_is_urgent():
    assert is_urgent(date(2024, 7, 4), today=TODAY) is True


def test_due_on_saturday_is_urgent():
    assert is_urgent(date(2024, 7, 20), today=TODAY) is True


def test_due_day_after_holiday_is_urgent():
    # Fri Jul 5 is the day after the Jul 4 holiday.
    assert is_urgent(date(2024, 7, 5), today=TODAY) is True


def test_due_none_not_urgent():
    assert is_urgent(None, today=TODAY) is False


def test_due_in_past_is_urgent():
    assert is_urgent(date(2024, 6, 28), today=TODAY) is True
