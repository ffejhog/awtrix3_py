"""AWTRIX3 Python Client Library."""

from ._version import __version__
from .builders import App, Notification
from .client import AwtrixClient
from .exceptions import (
    AwtrixError,
    HttpRequestFailed,
    MqttNotConnected,
    PayloadValidationError,
    TransportUnavailable,
)
from .utils import build_pages, color, fragments, safe_chart

__all__ = [
    "__version__",
    "AwtrixClient",
    "App", 
    "Notification",
    "AwtrixError",
    "TransportUnavailable",
    "MqttNotConnected", 
    "HttpRequestFailed",
    "PayloadValidationError",
    "color",
    "fragments",
    "safe_chart",
    "build_pages",
]