"""Unit tests for input validators."""

import pytest

from ebs.validators import (
    validate_email,
    validate_non_empty,
    validate_phone,
    validate_pincode,
)


@pytest.mark.parametrize("value", ["a@b.com", "user.name@example.co.in"])
def test_valid_emails(value):
    assert validate_email(value) == value


@pytest.mark.parametrize("value", ["", "no-at-sign", "a@b", "a@@b.com"])
def test_invalid_emails(value):
    with pytest.raises(ValueError):
        validate_email(value)


@pytest.mark.parametrize("value", ["9812345678", "+919812345678"])
def test_valid_phones(value):
    assert validate_phone(value)


@pytest.mark.parametrize("value", ["123", "abcdefg", "++123456789"])
def test_invalid_phones(value):
    with pytest.raises(ValueError):
        validate_phone(value)


def test_valid_pincode():
    assert validate_pincode("560001") == 560001


@pytest.mark.parametrize("value", ["12", "abcd", "1234567890"])
def test_invalid_pincode(value):
    with pytest.raises(ValueError):
        validate_pincode(value)


def test_non_empty():
    assert validate_non_empty("  hello  ", "Field") == "hello"
    with pytest.raises(ValueError):
        validate_non_empty("   ", "Field")
