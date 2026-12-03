"""Small HTTP client used by Streamlit and the runnable example.

Set API_URL to http://backend:8000 inside Compose or http://localhost:8000
locally. Every call has a timeout and failures are surfaced to the UI.
"""

import os
from typing import Any
import requests

API_URL = os.getenv("API_URL", "http://localhost:8000").rstrip("/")


class APIError(RuntimeError):
    """The backend is unreachable or rejected a request."""


def request(method: str, path: str, **kwargs: Any) -> dict | list:
    """Send JSON to the API and return the decoded response.

    Args:
        method: HTTP verb, for example "GET" or "POST".
        path: API path beginning with "/", for example "/carousels".
        **kwargs: Passed to requests.request, usually a json dictionary.

    Returns:
        Decoded JSON list or dictionary.

    Raises:
        APIError: Connection failure, timeout, invalid JSON or HTTP error.
            Mutations are not retried automatically because a timeout may occur
            after the server has already committed the write.
    """
    try:
        response = requests.request(method, f"{API_URL}{path}", timeout=10, **kwargs)
    except requests.RequestException as exc:
        raise APIError("Cannot reach the backend. Check that the API is running and API_URL is correct.") from exc
    if not response.ok:
        try:
            detail = response.json().get("detail", response.text)
        except ValueError:
            detail = response.text
        raise APIError(f"API returned {response.status_code}: {detail}")
    try:
        return response.json()
    except ValueError as exc:
        raise APIError("The backend returned an invalid JSON response.") from exc
