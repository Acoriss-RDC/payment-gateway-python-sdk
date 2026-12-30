# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.3.0] - 2026-12-30

### Added
- Direct mode: `create_session(mode="direct", mobile_money=...)` sends the mobile money prompt to the customer's phone, without the checkout page
- `get_providers()`: the mobile money operators available now
- `mode` in session and payment responses

### Changed
- Creating a direct session waits up to 60 seconds by default, because it makes several gateway calls. Other calls still wait 15 seconds
- Types: `checkout_url` can be `None`, in direct mode only

## [0.2.0] - 2026-12-30

### Added
- `APIError.retry_after`: seconds to wait, from the `Retry-After` header
- `SignerInterface` and `HmacSha256Signer` can be imported from the package root
- `PaymentCustomer` type, with the `name` returned by the API
- Requests identify the SDK and its version in the `User-Agent` header

### Changed
- An unknown `environment` raises `ValueError` instead of `KeyError`
- Types match the API: `transaction_id` and the three URLs are required in `PaymentSessionRequest`, amounts can be decimal, and fields the API can return as null are optional
- Payment IDs are escaped in the request URL

### Removed
- `service_id` in `PaymentService`: the API does not return it

### Fixed
- Documentation: amounts are in currency units, not cents

## [0.1.4] - 2026-12-30

### Fixed
- Sessions created without `service_id` no longer send `serviceId: null`, which the API rejected with 400
- API errors returned as a list raise `APIError` with the API's message instead of `AttributeError`

## [0.1.3] - 2025-12-16

### Added
- `service_id` field support across all payment-related TypedDict classes for payment categorization
- `service_id` parameter in `PaymentSessionRequest`, `PaymentSessionResponse`, `PaymentService`, and `RetrievePaymentResponse`
- Comprehensive test coverage for `service_id` field functionality
- Documentation and examples for `service_id` usage in README

### Improved
- Enhanced type safety with proper testing for optional `service_id` field behavior

## [0.1.2] - 2025-11-17

### Changed
- Updated documentation: removed "in cents" and "smallest currency unit" references from amount field descriptions
- Clarified that amount field is a plain integer value

## [0.1.0] - 2025-11-15

### Added
- Initial release of the Acoriss Payment Gateway Python SDK
- `PaymentGatewayClient` for creating sessions and retrieving payments
- HMAC-SHA256 signature support via `HmacSha256Signer`
- Custom signer interface via `SignerInterface`
- Comprehensive type hints using TypedDict
- Full test suite with pytest
- Support for Python 3.8+
- Automatic camelCase to snake_case conversion for API responses
- `APIError` exception for API error handling
- Environment support (sandbox/live)
- Configurable timeouts and base URLs

[0.2.0]: https://pypi.org/project/acoriss-payment-gateway/0.2.0/
[0.1.4]: https://pypi.org/project/acoriss-payment-gateway/0.1.4/
[0.1.3]: https://pypi.org/project/acoriss-payment-gateway/0.1.3/
[0.1.2]: https://pypi.org/project/acoriss-payment-gateway/0.1.2/
[0.1.0]: https://pypi.org/project/acoriss-payment-gateway/0.1.0/
