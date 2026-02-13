from __future__ import annotations

import os

from mcp.server.fastmcp import FastMCP

from web_search_mcp.fetch import visit_webpage_markdown
from web_search_mcp.search import web_search_markdown


TRANSPORT = os.getenv("WEB_SEARCH_MCP_TRANSPORT", "streamable-http")
HOST = os.getenv("WEB_SEARCH_MCP_HOST", "127.0.0.1")
PORT = int(os.getenv("WEB_SEARCH_MCP_PORT", "8000"))
SEARCH_ENGINE = os.getenv("WEB_SEARCH_MCP_SEARCH_ENGINE", "bing")
MAX_RESULTS = int(os.getenv("WEB_SEARCH_MCP_MAX_RESULTS", "10"))
REQUEST_TIMEOUT_SECONDS = float(os.getenv("WEB_SEARCH_MCP_REQUEST_TIMEOUT_SECONDS", "20"))
PAGE_MAX_OUTPUT_CHARS = int(os.getenv("WEB_SEARCH_MCP_PAGE_MAX_OUTPUT_CHARS", "40000"))

mcp = FastMCP("Web Search Service", host=HOST, port=PORT)


@mcp.tool(
    name="web_search",
    description="Perform a web search and return markdown-formatted results.",
)
def web_search(query: str) -> str:
    return web_search_markdown(
        query=query,
        engine=SEARCH_ENGINE,
        max_results=MAX_RESULTS,
        timeout=REQUEST_TIMEOUT_SECONDS,
    )


@mcp.tool(
    name="visit_webpage",
    description="Visit a webpage URL and return markdown-converted page content.",
)
def visit_webpage(url: str) -> str:
    return visit_webpage_markdown(
        url=url,
        max_output_length=PAGE_MAX_OUTPUT_CHARS,
        timeout=REQUEST_TIMEOUT_SECONDS,
    )


def run_server() -> None:
    if TRANSPORT == "streamable-http":
        mcp.run(transport="streamable-http")
        return
    if TRANSPORT == "stdio":
        mcp.run()
        return
    raise ValueError(f"Unsupported transport: {TRANSPORT}")


if __name__ == "__main__":
    run_server()

