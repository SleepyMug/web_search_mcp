from __future__ import annotations

import requests

from web_search_mcp.fetch import truncate_content, visit_webpage_markdown


class Response:
    def __init__(self, text: str) -> None:
        self.text = text

    @staticmethod
    def raise_for_status() -> None:
        return


def test_truncate_content() -> None:
    out = truncate_content("abcdef", max_length=3)
    assert out.startswith("abc")
    assert "truncated" in out


def test_visit_webpage_markdown_success() -> None:
    html = "<html><body><h1>Title</h1><p>Paragraph</p></body></html>"

    def fake_get(*args, **kwargs):  # noqa: ANN002, ANN003
        return Response(html)

    out = visit_webpage_markdown("https://example.com", max_output_length=1000, http_get=fake_get)
    assert "Title" in out
    assert "Paragraph" in out


def test_visit_webpage_timeout_message() -> None:
    def fake_get(*args, **kwargs):  # noqa: ANN002, ANN003
        raise requests.exceptions.Timeout("timeout")

    out = visit_webpage_markdown("https://example.com", http_get=fake_get)
    assert "timed out" in out


def test_visit_webpage_request_exception_message() -> None:
    def fake_get(*args, **kwargs):  # noqa: ANN002, ANN003
        raise requests.exceptions.RequestException("bad request")

    out = visit_webpage_markdown("https://example.com", http_get=fake_get)
    assert "Error fetching the webpage" in out

