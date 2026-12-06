"""Tests for HTTP fetching, retries, and error handling."""

from unittest.mock import MagicMock

import pytest
import requests

from scraper.exceptions import FetchError
from scraper.fetcher import fetch_html


def _mock_response(status_code: int = 200, text: str = "<html>ok</html>") -> MagicMock:
    resp = MagicMock()
    resp.status_code = status_code
    resp.text = text
    if status_code >= 400:
        http_err = requests.HTTPError(f"HTTP {status_code}", response=resp)
        resp.raise_for_status.side_effect = http_err
    else:
        resp.raise_for_status.return_value = None
    return resp


def test_fetch_html_success() -> None:
    session = MagicMock(spec=requests.Session)
    session.get.return_value = _mock_response(200, "<html>valid</html>")

    html = fetch_html("https://example.com", session=session, backoff_seconds=0)
    assert html == "<html>valid</html>"
    assert session.get.call_count == 1


def test_fetch_html_retries_on_503_then_succeeds() -> None:
    session = MagicMock(spec=requests.Session)
    session.get.side_effect = [
        _mock_response(503, "Service Unavailable"),
        _mock_response(200, "<html>recovered</html>"),
    ]

    html = fetch_html(
        "https://example.com", max_retries=3, backoff_seconds=0, session=session
    )
    assert html == "<html>recovered</html>"
    assert session.get.call_count == 2


def test_fetch_html_fails_immediately_on_404() -> None:
    session = MagicMock(spec=requests.Session)
    session.get.return_value = _mock_response(404, "Not Found")

    with pytest.raises(FetchError, match="404"):
        fetch_html(
            "https://example.com", max_retries=3, backoff_seconds=0, session=session
        )
    assert session.get.call_count == 1


def test_fetch_html_fails_on_timeout_after_retries() -> None:
    session = MagicMock(spec=requests.Session)
    session.get.side_effect = requests.Timeout("timed out")

    with pytest.raises(FetchError, match="after 2 attempts"):
        fetch_html(
            "https://example.com", max_retries=2, backoff_seconds=0, session=session
        )
    assert session.get.call_count == 2


def test_fetch_html_rejects_empty_body() -> None:
    session = MagicMock(spec=requests.Session)
    session.get.return_value = _mock_response(200, "   \n  ")

    with pytest.raises(FetchError, match="Empty HTML"):
        fetch_html(
            "https://example.com", max_retries=1, backoff_seconds=0, session=session
        )
