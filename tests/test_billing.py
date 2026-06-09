"""Unit tests for the pure billing calculations."""

import datetime as dt

import pytest

from ebs.billing import compute_bill


def test_bill_with_no_fine():
    bill = compute_bill(
        10,
        billed_on=dt.date(2024, 1, 1),
        due_date=dt.date(2024, 1, 15),
        unit_rate=150,
        fine_per_day=30,
        gst_rate=0.15,
    )
    assert bill.units == 10
    assert bill.base_amount == 1500.0
    assert bill.fine == 0
    assert bill.overdue_days == 0
    assert bill.gst == 225.0
    assert bill.total_amount == 1725.0
    assert bill.is_overdue is False


def test_bill_with_late_fine():
    bill = compute_bill(
        10,
        billed_on=dt.date(2024, 1, 20),
        due_date=dt.date(2024, 1, 15),
        unit_rate=150,
        fine_per_day=30,
        gst_rate=0.15,
    )
    assert bill.overdue_days == 5
    assert bill.fine == 150.0  # 5 days * 30
    # taxable = 1500 + 150 = 1650; gst = 247.5; total = 1897.5
    assert bill.gst == 247.5
    assert bill.total_amount == 1897.5
    assert bill.is_overdue is True


def test_zero_units():
    bill = compute_bill(0, billed_on=dt.date(2024, 1, 1), due_date=dt.date(2024, 1, 15))
    assert bill.base_amount == 0
    assert bill.total_amount == 0


def test_negative_units_rejected():
    with pytest.raises(ValueError):
        compute_bill(-5, billed_on=dt.date(2024, 1, 1), due_date=dt.date(2024, 1, 15))
