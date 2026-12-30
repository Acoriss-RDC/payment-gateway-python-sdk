"""Tests for the errors module."""

from typing import Any, Dict, Optional

import pytest

from acoriss_payment_gateway.errors import APIError, error_message


def test_api_error_basic() -> None:
    """Test basic APIError creation."""
    error = APIError("Something went wrong")
    assert str(error) == "APIError: Something went wrong"
    assert error.message == "Something went wrong"
    assert error.status is None
    assert error.data is None
    assert error.headers is None


def test_api_error_with_status() -> None:
    """Test APIError with status code."""
    error = APIError("Not found", status=404)
    assert str(error) == "APIError(404): Not found"
    assert error.status == 404


def test_api_error_with_all_fields() -> None:
    """Test APIError with all fields."""
    error = APIError(
        "Validation failed",
        status=400,
        data={"errors": ["field required"]},
        headers={"content-type": "application/json"},
    )
    assert error.message == "Validation failed"
    assert error.status == 400
    assert error.data == {"errors": ["field required"]}
    assert error.headers == {"content-type": "application/json"}


def test_api_error_repr() -> None:
    """Test APIError repr."""
    error = APIError("Test", status=500, data={"error": "internal"})
    repr_str = repr(error)
    assert "APIError" in repr_str
    assert "Test" in repr_str
    assert "500" in repr_str


@pytest.mark.parametrize(
    ("body", "expected"),
    [
        ({"error": "Too Many Requests", "message": "Rate limit exceeded."}, "Rate limit exceeded."),
        ([{"message": "Session not found"}], "Session not found"),
        (
            [
                {"path": ["amount"], "message": "Too small"},
                {"path": ["services", 0, "name"], "message": "Required"},
            ],
            "amount: Too small; services.0.name: Required",
        ),
        ([], None),
        (["unexpected"], None),
        ({"message": None}, None),
        ("<html>Bad gateway</html>", None),
        (None, None),
    ],
)
def test_error_message(body: Any, expected: Optional[str]) -> None:
    """Test message extraction from every error body format."""
    assert error_message(body) == expected


@pytest.mark.parametrize(
    ("headers", "expected"),
    [({"Retry-After": "30"}, 30), ({"retry-after": "5"}, 5), ({"Retry-After": "soon"}, None), ({}, None), (None, None)],
)
def test_retry_after(headers: Optional[Dict[str, str]], expected: Optional[int]) -> None:
    """Test the Retry-After header on errors."""
    assert APIError("Rate limit exceeded", status=429, headers=headers).retry_after == expected
