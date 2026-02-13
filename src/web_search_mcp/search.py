# Portions of this file are adapted from:
# https://github.com/huggingface/smolagents/blob/main/src/smolagents/default_tools.py
# (Apache License 2.0, copyright The HuggingFace Inc. team).
# See NOTICE and LICENSES/Apache-2.0-smolagents.txt for details.

from __future__ import annotations

from dataclasses import dataclass
from html.parser import HTMLParser
from typing import Callable
import xml.etree.ElementTree as ET

import requests


HTTPGet = Callable[..., requests.Response]


@dataclass
class SearchResult:
    title: str
    link: str
    description: str


class DuckDuckGoLiteParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.results: list[SearchResult] = []
        self.current: dict[str, str | list[str]] = {}
        self.capture_title = False
        self.capture_description = False
        self.capture_link = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attrs_map = dict(attrs)
        if tag == "a" and attrs_map.get("class") == "result-link":
            self.capture_title = True
        elif tag == "td" and attrs_map.get("class") == "result-snippet":
            self.capture_description = True
        elif tag == "span" and attrs_map.get("class") == "link-text":
            self.capture_link = True

    def handle_endtag(self, tag: str) -> None:
        if tag == "a" and self.capture_title:
            self.capture_title = False
        elif tag == "td" and self.capture_description:
            self.capture_description = False
        elif tag == "span" and self.capture_link:
            self.capture_link = False
        elif tag == "tr":
            if {"title", "description", "link"} <= self.current.keys():
                description = " ".join(self.current["description"])  # type: ignore[arg-type]
                self.results.append(
                    SearchResult(
                        title=str(self.current["title"]),
                        link=str(self.current["link"]),
                        description=description,
                    )
                )
            self.current = {}

    def handle_data(self, data: str) -> None:
        cleaned = data.strip()
        if not cleaned:
            return
        if self.capture_title:
            self.current["title"] = cleaned
        elif self.capture_description:
            self.current.setdefault("description", [])
            self.current["description"].append(cleaned)  # type: ignore[index]
        elif self.capture_link:
            if cleaned.startswith("http://") or cleaned.startswith("https://"):
                self.current["link"] = cleaned
            else:
                self.current["link"] = f"https://{cleaned}"


def parse_bing_rss(xml_text: str, max_results: int = 10) -> list[SearchResult]:
    root = ET.fromstring(xml_text)
    items = root.findall(".//item")
    results: list[SearchResult] = []
    for item in items[:max_results]:
        title = item.findtext("title") or ""
        link = item.findtext("link") or ""
        description = item.findtext("description") or ""
        if title and link:
            results.append(SearchResult(title=title, link=link, description=description))
    return results


def parse_duckduckgo_lite(html_text: str, max_results: int = 10) -> list[SearchResult]:
    parser = DuckDuckGoLiteParser()
    parser.feed(html_text)
    return parser.results[:max_results]


def search_bing(
    query: str,
    max_results: int = 10,
    timeout: float = 20.0,
    http_get: HTTPGet | None = None,
) -> list[SearchResult]:
    get = http_get or requests.get
    response = get(
        "https://www.bing.com/search",
        params={"q": query, "format": "rss"},
        timeout=timeout,
    )
    response.raise_for_status()
    return parse_bing_rss(response.text, max_results=max_results)


def search_duckduckgo(
    query: str,
    max_results: int = 10,
    timeout: float = 20.0,
    http_get: HTTPGet | None = None,
) -> list[SearchResult]:
    get = http_get or requests.get
    response = get(
        "https://lite.duckduckgo.com/lite/",
        params={"q": query},
        headers={"User-Agent": "Mozilla/5.0"},
        timeout=timeout,
    )
    response.raise_for_status()
    return parse_duckduckgo_lite(response.text, max_results=max_results)


def search_web(
    query: str,
    engine: str = "bing",
    max_results: int = 10,
    timeout: float = 20.0,
    http_get: HTTPGet | None = None,
) -> list[SearchResult]:
    if engine == "bing":
        return search_bing(query=query, max_results=max_results, timeout=timeout, http_get=http_get)
    if engine == "duckduckgo":
        return search_duckduckgo(query=query, max_results=max_results, timeout=timeout, http_get=http_get)
    raise ValueError(f"Unsupported search engine: {engine}")


def format_search_results(results: list[SearchResult]) -> str:
    return "## Search Results\n\n" + "\n\n".join(
        [
            f"{idx}. [{result.title}]({result.link})\n{result.description}"
            for idx, result in enumerate(results, start=1)
        ]
    )


def web_search_markdown(
    query: str,
    engine: str = "bing",
    max_results: int = 10,
    timeout: float = 20.0,
    http_get: HTTPGet | None = None,
) -> str:
    results = search_web(query=query, engine=engine, max_results=max_results, timeout=timeout, http_get=http_get)
    if not results:
        raise ValueError(f"No results found for query: {query!r}")
    return format_search_results(results)
