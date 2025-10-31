"""Error handling utilities for API interactions"""

import logging
from typing import Any

logger = logging.getLogger(__name__)


class APIError(Exception):
    """Base exception for API errors"""

    pass


class AuthenticationError(APIError):
    """Authentication failed"""

    pass


class RateLimitError(APIError):
    """Rate limit exceeded"""

    pass


class ValidationError(APIError):
    """Invalid parameters"""

    pass


class NotFoundError(APIError):
    """Resource not found"""

    pass


class ServerError(APIError):
    """Server error"""

    pass


def handle_api_error(response: Any) -> None:
    """
    Handle API error responses

    Args:
        response: HTTP response object (httpx.Response)

    Raises:
        Appropriate APIError subclass
    """
    status = response.status_code

    try:
        error_data = response.json()
        message = error_data.get("message", response.text)
    except Exception:
        message = response.text

    logger.error(f"API error {status}: {message}")

    if status in (401, 403):
        raise AuthenticationError(
            "Authentication failed. Please check your CBB_ANALYTICS_API_KEY environment variable."
        )
    elif status == 429:
        raise RateLimitError("Rate limit exceeded. Please try again later.")
    elif status == 400:
        raise ValidationError(f"Invalid parameters: {message}")
    elif status == 404:
        raise NotFoundError(f"Endpoint not found: {message}")
    elif status >= 500:
        raise ServerError(f"API server error ({status}). Please try again later.")
    else:
        raise APIError(f"API error ({status}): {message}")
