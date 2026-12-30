"""Type definitions for the Acoriss Payment Gateway SDK."""

from typing import List, Literal, Optional, Protocol, TypedDict, Union

Environment = Literal["sandbox", "live"]
PaymentStatus = Literal["P", "S", "C"]  # P = Pending, S = Succeeded, C = Canceled


# redirect: the customer pays on the checkout page.
# direct: the mobile money prompt is sent to the customer's phone at once, without a page.
SessionMode = Literal["redirect", "direct"]


class SignerProtocol(Protocol):
    """Protocol for custom signature implementations."""

    def sign(self, data: str) -> str:
        """Sign the given data and return the signature.

        Args:
            data: The data to sign (usually JSON string or payment ID)

        Returns:
            The computed signature as a hex string
        """
        ...


class CustomerInfo(TypedDict, total=False):
    """Customer information for payment session."""

    email: str
    name: str
    phone: str


class ServiceItem(TypedDict, total=False):
    """Service item included in payment."""

    name: str
    price: Union[int, float]  # in currency units: 12.5 is 12.50 USD
    description: str
    quantity: int


class _PaymentSessionRequired(TypedDict):
    """Fields the API requires to create a payment session."""

    amount: Union[int, float]  # in currency units: 5000 is 5,000 USD
    currency: str  # e.g., "USD"
    customer: CustomerInfo
    transaction_id: str  # merchant reference: unique, at most 50 characters
    callback_url: str
    cancel_url: str
    success_url: str


class PaymentSessionRequest(_PaymentSessionRequired, total=False):
    """Arguments of ``create_session``, to pass as ``create_session(**request)``."""

    description: str
    service_id: str  # categorization of the payment
    services: List[ServiceItem]


class MobileMoney(TypedDict):
    """Who to charge in direct mode."""

    phone_number: str  # DR Congo only, e.g. "+243812345678"
    provider_id: str  # from get_providers(): IDs can change, never hardcode or store them


class _DirectSessionRequired(TypedDict):
    """Fields the API requires to create a direct session."""

    mode: Literal["direct"]
    mobile_money: MobileMoney
    amount: Union[int, float]  # in currency units: 5000 is 5,000 USD
    currency: str  # e.g., "USD"
    customer: CustomerInfo
    transaction_id: str  # merchant reference: unique, at most 50 characters
    callback_url: str


class DirectSessionRequest(_DirectSessionRequired, total=False):
    """Arguments of ``create_session`` in direct mode, to pass as ``create_session(**request)``."""

    cancel_url: str
    success_url: str
    description: str
    service_id: str  # categorization of the payment
    services: List[ServiceItem]


class MobileMoneyProvider(TypedDict):
    """A mobile money operator available now."""

    provider_id: str
    provider_name: str
    country: str
    image: Optional[str]


class PaymentCustomer(TypedDict):
    """Customer information in API responses."""

    email: Optional[str]
    name: Optional[str]
    phone: Optional[str]


class _SessionDirectFields(TypedDict, total=False):
    """Fields that depend on the session mode."""

    mode: SessionMode
    status: Union[PaymentStatus, str]  # direct mode only, usually P


class PaymentSessionResponse(_SessionDirectFields):
    """Response from creating a payment session."""

    id: str
    amount: Union[int, float]  # in currency units
    currency: str
    description: Optional[str]
    checkout_url: Optional[str]  # None in direct mode
    customer: PaymentCustomer
    created_at: str  # ISO date string
    service_id: Optional[str]  # categorization of the payment


class PaymentService(TypedDict):
    """Service details in payment response."""

    id: str
    name: str
    description: Optional[str]
    quantity: Optional[int]
    price: Union[int, float, None]  # in currency units
    currency: Optional[str]  # ISO 4217 or null
    session_id: str
    created_at: str  # ISO date string


class _RetrievePaymentOptional(TypedDict, total=False):
    mode: SessionMode


class RetrievePaymentResponse(_RetrievePaymentOptional):
    """Response from retrieving a payment."""

    id: str
    amount: Union[int, float]  # in currency units
    currency: str  # ISO 4217
    description: Optional[str]
    transaction_id: str
    customer: PaymentCustomer
    created_at: str  # ISO date string
    expired: bool
    services: List[PaymentService]
    # Usually P, S or C, or F for a refused direct payment. Other gateway codes are passed through.
    status: Union[PaymentStatus, str]
    service_id: Optional[str]  # categorization of the payment


class ClientConfig(TypedDict, total=False):
    """Configuration for PaymentGatewayClient."""

    api_key: str
    api_secret: Optional[str]
    environment: Optional[Environment]
    base_url: Optional[str]
    signer: Optional[SignerProtocol]
    timeout: Optional[float]
