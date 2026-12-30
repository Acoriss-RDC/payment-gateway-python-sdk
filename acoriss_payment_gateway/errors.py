"""Error classes for the Acoriss Payment Gateway SDK."""

from typing import Any, Dict, Optional


def error_message(data: Any) -> Optional[str]:
    """Extract a readable message from an API error body.

    The API answers with either ``{"message": ...}`` or a list of issues such as
    ``[{"path": ["amount"], "message": ...}]``.
    """
    messages = []
    for issue in data if isinstance(data, list) else [data]:
        if not isinstance(issue, dict) or not isinstance(issue.get("message"), str):
            continue
        path = issue.get("path")
        field = ".".join(str(part) for part in path) if isinstance(path, list) else ""
        messages.append(f"{field}: {issue['message']}" if field else issue["message"])
    return "; ".join(messages) or None


class APIError(Exception):
    """Exception raised when API requests fail."""

    def __init__(
        self,
        message: str,
        status: Optional[int] = None,
        data: Optional[Any] = None,
        headers: Optional[Dict[str, str]] = None,
    ) -> None:
        """Initialize APIError.

        Args:
            message: Error message
            status: HTTP status code
            data: Response data
            headers: Response headers
        """
        super().__init__(message)
        self.message = message
        self.status = status
        self.data = data
        self.headers = headers

    @property
    def retry_after(self) -> Optional[int]:
        """Seconds to wait before retrying, from the Retry-After header (sent with 429)."""
        for name, value in (self.headers or {}).items():
            if name.lower() == "retry-after" and value.strip().isdecimal():
                return int(value)
        return None

    def __str__(self) -> str:
        """Return string representation of the error."""
        if self.status:
            return f"APIError({self.status}): {self.message}"
        return f"APIError: {self.message}"

    def __repr__(self) -> str:
        """Return detailed representation of the error."""
        return (
            f"APIError(message={self.message!r}, status={self.status!r}, data={self.data!r}, headers={self.headers!r})"
        )
