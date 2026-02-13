from __future__ import annotations

import pytest

pytest.importorskip("mcp")

from web_search_mcp import server


def test_server_web_search_tool_calls_search_impl(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_search_markdown(**kwargs) -> str:  # noqa: ANN003
        assert kwargs["query"] == "hello"
        assert kwargs["engine"] == server.SEARCH_ENGINE
        return "## Search Results\n\n1. [x](https://x)\ny"

    monkeypatch.setattr(server, "web_search_markdown", fake_search_markdown)
    out = server.web_search("hello")
    assert out.startswith("## Search Results")


def test_server_visit_webpage_tool_calls_fetch_impl(monkeypatch: pytest.MonkeyPatch) -> None:
    def fake_visit_markdown(**kwargs) -> str:  # noqa: ANN003
        assert kwargs["url"] == "https://example.com"
        return "# Example"

    monkeypatch.setattr(server, "visit_webpage_markdown", fake_visit_markdown)
    out = server.visit_webpage("https://example.com")
    assert out == "# Example"


def test_run_server_streamable_http_transport(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[tuple[tuple, dict]] = []

    class FakeMCP:
        def run(self, *args, **kwargs):  # noqa: ANN002, ANN003
            calls.append((args, kwargs))

    monkeypatch.setattr(server, "mcp", FakeMCP())
    monkeypatch.setattr(server, "TRANSPORT", "streamable-http")
    server.run_server()
    assert calls == [((), {"transport": "streamable-http"})]


def test_run_server_stdio_transport(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[tuple[tuple, dict]] = []

    class FakeMCP:
        def run(self, *args, **kwargs):  # noqa: ANN002, ANN003
            calls.append((args, kwargs))

    monkeypatch.setattr(server, "mcp", FakeMCP())
    monkeypatch.setattr(server, "TRANSPORT", "stdio")
    server.run_server()
    assert calls == [((), {})]

