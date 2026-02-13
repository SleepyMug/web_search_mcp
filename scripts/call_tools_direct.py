#!/usr/bin/env python
from __future__ import annotations

import argparse

from web_search_mcp.fetch import visit_webpage_markdown
from web_search_mcp.search import web_search_markdown


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Call web_search and visit_webpage directly (without MCP).",
    )
    parser.add_argument(
        "--query",
        default="Model Context Protocol",
        help="Search query for web_search.",
    )
    parser.add_argument(
        "--url",
        default="https://modelcontextprotocol.io/",
        help="URL for visit_webpage.",
    )
    parser.add_argument(
        "--engine",
        choices=["bing", "duckduckgo"],
        default="bing",
        help="Search engine used by web_search.",
    )
    parser.add_argument(
        "--max-results",
        type=int,
        default=5,
        help="Maximum number of search results.",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=20.0,
        help="HTTP timeout in seconds.",
    )
    parser.add_argument(
        "--page-max-output",
        type=int,
        default=4000,
        help="Maximum chars returned by visit_webpage.",
    )
    return parser


def main() -> None:
    args = build_parser().parse_args()

    search_output = web_search_markdown(
        query=args.query,
        engine=args.engine,
        max_results=args.max_results,
        timeout=args.timeout,
    )

    page_output = visit_webpage_markdown(
        url=args.url,
        max_output_length=args.page_max_output,
        timeout=args.timeout,
    )

    print("=== web_search output ===")
    print(search_output)
    print()
    print("=== visit_webpage output ===")
    print(page_output)


if __name__ == "__main__":
    main()

