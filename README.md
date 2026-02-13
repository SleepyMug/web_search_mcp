# web-search-mcp

Simple MCP server exposing:

1. `web_search`
2. `visit_webpage`

It is built with `FastMCP` and runs in Streamable HTTP mode by default.

## Install

```bash
pip install -e .
```

## Run

```bash
web-search-mcp
```

Default endpoint:

`http://127.0.0.1:8000/mcp`

## Config

Set via environment variables:

- `WEB_SEARCH_MCP_TRANSPORT` (default: `streamable-http`, alternative: `stdio`)
- `WEB_SEARCH_MCP_HOST` (default: `127.0.0.1`)
- `WEB_SEARCH_MCP_PORT` (default: `8000`)
- `WEB_SEARCH_MCP_SEARCH_ENGINE` (default: `bing`, alternative: `duckduckgo`)
- `WEB_SEARCH_MCP_MAX_RESULTS` (default: `10`)
- `WEB_SEARCH_MCP_REQUEST_TIMEOUT_SECONDS` (default: `20`)
- `WEB_SEARCH_MCP_PAGE_MAX_OUTPUT_CHARS` (default: `40000`)

Example (switch to DuckDuckGo):

```bash
WEB_SEARCH_MCP_SEARCH_ENGINE=duckduckgo web-search-mcp
```

## Use with smolagents

```python
from smolagents import MCPClient, CodeAgent

server_params = {"url": "http://127.0.0.1:8000/mcp", "transport": "streamable-http"}

with MCPClient(server_params) as tools:
    agent = CodeAgent(tools=tools, model=model, add_base_tools=True)
    agent.run("Find the latest updates about MCP.")
```

## Tests

```bash
pytest -q
```

## Source Attribution

The implementation in this repository was based on the upstream GitHub project:

- `https://github.com/huggingface/smolagents`

The local files inspected during development (for example `../smolagents/...`) are a local checkout of that GitHub repository, and those upstream files were used as the reference source.

Key upstream references:

1. `https://github.com/huggingface/smolagents/blob/main/src/smolagents/default_tools.py`
For `WebSearchTool` and `VisitWebpageTool` behavior patterns (search parsing, markdown formatting, truncation, and request error handling).

2. `https://github.com/huggingface/smolagents/blob/main/tests/test_tools.py`
For FastMCP transport usage patterns.

3. `https://github.com/huggingface/smolagents/blob/main/tests/test_mcp_client.py`
For MCP tool exposure and calling expectations.

4. `https://github.com/huggingface/smolagents/blob/main/examples/structured_output_tool.py`
For a minimal FastMCP server/tool declaration structure.

5. `https://github.com/huggingface/smolagents/blob/main/docs/source/en/tutorials/tools.md`
For smolagents MCP client connection examples.

## License And Compliance Notes

This repository now includes explicit third-party compliance files for the `smolagents`-derived portions:

- `NOTICE`
- `LICENSES/Apache-2.0-smolagents.txt`

Adapted code is marked directly in:

- `src/web_search_mcp/search.py`
- `src/web_search_mcp/fetch.py`
