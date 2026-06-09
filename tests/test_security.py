"""Unit tests for password hashing."""

import pytest

from ebs.security import hash_password, verify_password


def test_hash_is_not_plaintext():
    hashed = hash_password("super-secret")
    assert "super-secret" not in hashed
    assert hashed.startswith("pbkdf2_sha256$")


def test_verify_correct_password():
    hashed = hash_password("correct horse battery staple")
    assert verify_password("correct horse battery staple", hashed) is True


def test_verify_wrong_password():
    hashed = hash_password("correct horse battery staple")
    assert verify_password("wrong password", hashed) is False


def test_salt_makes_hashes_unique():
    assert hash_password("same") != hash_password("same")


def test_empty_password_rejected():
    with pytest.raises(ValueError):
        hash_password("")


def test_malformed_stored_hash_returns_false():
    assert verify_password("anything", "not-a-valid-hash") is False
