"""Exception hierarchy for awtrix3 library."""


class AwtrixError(Exception):
    """Base exception for all awtrix3 related errors."""


class TransportUnavailable(AwtrixError):
    """Raised when no transport (MQTT/HTTP) is available or configured."""


class MqttNotConnected(AwtrixError):
    """Raised when attempting MQTT operations without being connected."""


class HttpRequestFailed(AwtrixError):
    """Raised when HTTP requests fail."""

    def __init__(self, status_code: int, response_body: str = "") -> None:
        self.status_code = status_code
        self.response_body = response_body
        super().__init__(f"HTTP {status_code}: {response_body}")


class PayloadValidationError(AwtrixError):
    """Raised when payload validation fails."""