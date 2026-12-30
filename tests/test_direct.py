"""Tests for direct mobile money sessions."""

import hashlib
import hmac
import json
from typing import Any, Optional

import pytest
import requests
from pytest_mock import MockerFixture

from acoriss_payment_gateway import APIError, DirectSessionRequest, PaymentGatewayClient

REQUEST: DirectSessionRequest = {
    "mode": "direct",
    "mobile_money": {"phone_number": "+243812345678", "provider_id": "p1"},
    "amount": 10,
    "currency": "USD",
    "customer": {"email": "a@example.com", "name": "A"},
    "callback_url": "https://example.com/callback",
    "transaction_id": "order_1",
}


def sign(data: str) -> str:
    return hmac.new(b"secret", data.encode(), hashlib.sha256).hexdigest()


def response(body: Any, status: int = 200) -> requests.Response:
    res = requests.Response()
    res.status_code = status
    res._content = json.dumps(body).encode()
    return res


def make_client(timeout: Optional[float] = None) -> PaymentGatewayClient:
    return PaymentGatewayClient(api_key="key", api_secret="secret", timeout=timeout)


def test_get_providers(mocker: MockerFixture) -> None:
    """Providers are requested with a signature and returned in snake_case."""
    body = [{"providerId": "p1", "providerName": "M-Pesa", "country": "CD", "image": None}]
    get = mocker.patch("requests.get", return_value=response(body))

    assert make_client().get_providers() == [
        {"provider_id": "p1", "provider_name": "M-Pesa", "country": "CD", "image": None}
    ]
    assert get.call_args[0][0].endswith("/api/v1/providers")
    assert get.call_args[1]["headers"]["X-SIGNATURE"] == sign("providers")


def test_get_providers_without_signature() -> None:
    """Providers need a signature."""
    with pytest.raises(ValueError, match="No signature available"):
        PaymentGatewayClient(api_key="key").get_providers()


def test_create_direct_session(mocker: MockerFixture) -> None:
    """A direct session sends camelCase fields and has no checkout page."""
    body = {"id": "s1", "mode": "direct", "status": "P", "checkoutUrl": None}
    post = mocker.patch("requests.post", return_value=response(body))

    session = make_client().create_session(**REQUEST)

    assert session["checkout_url"] is None
    assert session["status"] == "P"
    sent = json.loads(post.call_args[1]["data"])
    assert sent["mode"] == "direct"
    assert sent["mobileMoney"] == {"phoneNumber": "+243812345678", "providerId": "p1"}
    assert "cancelUrl" not in sent


def test_refused_direct_session(mocker: MockerFixture) -> None:
    """A refusal exposes the session id."""
    body = [{"message": "Mobile money request refused", "sessionId": "s1"}]
    mocker.patch("requests.post", return_value=response(body, 502))

    with pytest.raises(APIError) as error:
        make_client().create_session(**REQUEST)

    assert error.value.status == 502
    assert error.value.data[0]["sessionId"] == "s1"


def test_direct_timeout(mocker: MockerFixture) -> None:
    """Direct sessions wait longer, unless a timeout is set."""
    post = mocker.patch("requests.post", side_effect=lambda *_, **__: response({}))

    make_client().create_session(**REQUEST)
    make_client().create_session(amount=10, currency="USD", customer={})
    make_client(timeout=5).create_session(**REQUEST)

    assert [call[1]["timeout"] for call in post.call_args_list] == [60.0, 15.0, 5]
