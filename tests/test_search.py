from __future__ import annotations

import pytest

from web_search_mcp.search import (
    format_search_results,
    parse_bing_rss,
    parse_duckduckgo_lite,
    search_web,
    web_search_markdown,
)


def test_parse_bing_rss_extracts_results() -> None:
    xml = """
    <rss>
      <channel>
        <item>
          <title>Example Title</title>
          <link>https://example.com/a</link>
          <description>Example Description</description>
        </item>
        <item>
          <title>Another</title>
          <link>https://example.com/b</link>
          <description>Second Description</description>
        </item>
      </channel>
    </rss>
    """
    results = parse_bing_rss(xml, max_results=1)
    assert len(results) == 1
    assert results[0].title == "Example Title"
    assert results[0].link == "https://example.com/a"
    assert results[0].description == "Example Description"


def test_parse_duckduckgo_lite_extracts_results() -> None:
    html = """
    <table>
      <tr>
        <td><a class="result-link">First Result</a></td>
        <td class="result-snippet">First snippet</td>
        <td><span class="link-text">example.com/first</span></td>
      </tr>
    </table>
    """
    results = parse_duckduckgo_lite(html, max_results=10)
    assert len(results) == 1
    assert results[0].title == "First Result"
    assert results[0].link == "https://example.com/first"
    assert results[0].description == "First snippet"


def test_format_search_results_markdown() -> None:
    xml = """
    <rss><channel><item><title>T</title><link>https://x</link><description>D</description></item></channel></rss>
    """
    results = parse_bing_rss(xml)
    output = format_search_results(results)
    assert output.startswith("## Search Results")
    assert "[T](https://x)" in output


def test_web_search_markdown_raises_when_empty() -> None:
    class Response:
        text = "<rss><channel></channel></rss>"

        @staticmethod
        def raise_for_status() -> None:
            return

    def fake_get(*args, **kwargs):  # noqa: ANN002, ANN003
        return Response()

    with pytest.raises(ValueError, match="No results found"):
        web_search_markdown(query="q", engine="bing", http_get=fake_get)


def test_search_web_rejects_unsupported_engine() -> None:
    with pytest.raises(ValueError, match="Unsupported search engine"):
        search_web(query="hello", engine="not-real")

