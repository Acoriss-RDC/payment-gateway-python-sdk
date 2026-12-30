# Acoriss Payment Gateway SDK (Python)

A lightweight Python SDK to create payment sessions with the Acoriss payment gateway.

## Installation

Using pip:

```bash
pip install acoriss-payment-gateway
```

## Quick Start

```python
from acoriss_payment_gateway import PaymentGatewayClient

client = PaymentGatewayClient(
    api_key="your-api-key",
    api_secret="your-api-secret",  # enables automatic HMAC-SHA256 signing
    environment="sandbox",  # or "live"
)

session = client.create_session(
    amount=5000,  # 5,000 USD, not cents
    currency="USD",
    customer={
        "email": "john@example.com",
        "name": "John Doe",
        "phone": "+1234567890"
    },
    description="Payment for Order #1234",
    callback_url="https://example.com/api/callback",
    cancel_url="https://example.com/cancel",
    success_url="https://example.com/success",
    transaction_id="order_1234",  # unique for each session
    service_id="your-service-id",  # optional: categorize the payment
    services=[
        {
            "name": "express_delivery",
            "price": 1500,
            "description": "Express delivery service",
            "quantity": 1
        }
    ]
)

print("Checkout URL:", session["checkout_url"])
```

`transaction_id` and the three URLs are required by the API. The URLs must be public: `localhost` and private addresses are rejected.

### Direct mobile money (no checkout page)

Send the confirmation prompt straight to the customer's phone. Let the customer pick an operator first:

```python
providers = client.get_providers()
# [{"provider_id": ..., "provider_name": ..., "country": ..., "image": ...}]

session = client.create_session(
    mode="direct",
    mobile_money={"phone_number": "+243812345678", "provider_id": chosen_provider_id},
    amount=10,
    currency="USD",
    customer={"email": "john@example.com", "name": "John Doe"},
    callback_url="https://example.com/api/callback",
    transaction_id="order_1235",
)

print(session["status"])  # 'P': waiting for the customer to confirm
```

- Provider IDs can change: call `get_providers` each time, never hardcode or store them.
- Only DR Congo numbers (+243) are accepted.
- `cancel_url` and `success_url` are optional, and `checkout_url` is `None`.
- The result arrives by webhook. You can also call `get_payment(session["id"])`.
- 400: a field is wrong and nothing was saved. Fix it and reuse the `transaction_id`.
- 429: more than 3 prompts to the same number in a minute.
- 502 with a `sessionId` in `e.data[0]`: the payment was refused. Retry with a new `transaction_id`.
- If the call times out, the prompt may have been sent. Wait for the webhook before charging again.

### Retrieve Payment Status

```python
payment = client.get_payment(session["id"])

print("Payment Status:", payment["status"])  # 'P' | 'S' | 'C'
print("Amount:", payment["amount"])
print("Expired:", payment["expired"])
print("Services:", payment["services"])
```

Payment status values:
- `'P'` - Pending: Payment is awaiting completion
- `'S'` - Succeeded: Payment was successful
- `'C'` - Canceled: Payment was canceled or failed
- `'F'` - Failed: The gateway refused a direct payment

The gateway's status is passed through as is, so handle unknown values as not paid.

### Confirm webhooks

Webhooks are not signed. When you receive one, confirm the payment with `get_payment` before fulfilling the order.

## Signature

By default the SDK computes `X-SIGNATURE` as `HMAC-SHA256(body, apiSecret)` if you provide `api_secret`.

If your gateway uses a different signing algorithm, you can:

- Provide a custom signer:

```python
from acoriss_payment_gateway import PaymentGatewayClient, SignerInterface

class CustomSigner(SignerInterface):
    def sign(self, data: str) -> str:
        return my_custom_signature(data)

client = PaymentGatewayClient(
    api_key="...",
    signer=CustomSigner()
)
```

- Or override per call:

```python
client.create_session(..., signature_override="precomputed-signature")
```

## Configuration

- `api_key`: str (required)
- `api_secret`: str (optional; enables default HMAC-SHA256 signature)
- `signer`: SignerInterface (optional; custom signer)
- `environment`: "sandbox" | "live" (default: "sandbox")
- `base_url`: str (optional override of base URL)
- `timeout`: float (default: 15.0 seconds, or 60.0 to create a direct session)

## API

### Methods

#### `create_session(amount, currency, customer, ...)`

Creates a new payment session. Pass the fields as keyword arguments, or a dict as `create_session(**request)`.

**Parameters:**
- `amount`: int or float - Amount in currency units (at least 1)
- `currency`: str - Currency code (e.g., "USD")
- `customer`: dict - Customer info with email, name, and optional phone
- `description`: str (optional) - Payment description
- `callback_url`: str (required) - Webhook callback URL
- `cancel_url`: str (required except in direct mode) - Cancel redirect URL
- `success_url`: str (required except in direct mode) - Success redirect URL
- `transaction_id`: str (required) - Merchant reference, unique and at most 50 characters
- `service_id`: str (optional) - Service categorization identifier
- `services`: list (optional) - List of service items
- `mode`: "redirect" | "direct" (default: "redirect")
- `mobile_money`: dict (required in direct mode) - `phone_number` and `provider_id`
- `signature_override`: str (optional) - Custom signature

**Returns:** dict - Session details with checkout URL

#### `get_payment(payment_id, signature_override=None)`

Retrieves payment status and details by payment ID.

**Parameters:**
- `payment_id`: str - The session ID returned by `create_session`
- `signature_override`: str (optional) - Custom signature

**Returns:** dict - Payment details including status, services, and customer info

#### `get_providers(signature_override=None)`

Lists the mobile money operators available now, for direct sessions.

**Returns:** list of dicts - `provider_id`, `provider_name`, `country` and `image`

## Error Handling

Errors raise `APIError` with `status`, `data`, and `headers` from the HTTP response when available. The message includes the field at fault, for example `amount: Too small`.

```python
from acoriss_payment_gateway import APIError

try:
    session = client.create_session(...)
except APIError as e:
    print(f"Status: {e.status}")
    print(f"Message: {e.message}")
    print(f"Data: {e.data}")
    print(f"Retry after: {e.retry_after}")  # seconds, on 429 responses
```

## Development

```bash
# Install dependencies
pip install -r requirements-dev.txt

# Run tests
pytest

# Run tests with coverage
pytest --cov=acoriss_payment_gateway --cov-report=html

# Type checking
mypy acoriss_payment_gateway

# Linting
ruff check acoriss_payment_gateway
```

## License

MIT
