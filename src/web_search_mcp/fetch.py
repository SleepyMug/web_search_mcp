# Portions of this file are adapted from:
# https://github.com/huggingface/smolagents/blob/main/src/smolagents/default_tools.py
# (Apache License 2.0, copyright The HuggingFace Inc. team).
# See NOTICE and LICENSES/Apache-2.0-smolagents.txt for details.

from __future__ import annotations

import re
from typing import Callable

import requests
from markdownify import markdownify
from requests.exceptions import RequestException


HTTPGet = Callable[..., requests.Response]


def truncate_content(content: str, max_length: int) -> str:
    if len(content) <= max_length:
        return content
    suffix = f"\n..._This content has been truncated to stay below {max_length} characters_...\n"
    return content[:max_length] + suffix


def visit_webpage_markdown(
    url: str,
    max_output_length: int = 40000,
    timeout: float = 20.0,
    http_get: HTTPGet | None = None,
) -> str:
    get = http_get or requests.get
    try:
        response = get(url, timeout=timeout)
        response.raise_for_status()
        markdown_content = markdownify(response.text).strip()
        markdown_content = re.sub(r"\n{3,}", "\n\n", markdown_content)
        return truncate_content(markdown_content, max_output_length)
    except requests.exceptions.Timeout:
        return "The request timed out. Please try again later or check the URL."
    except RequestException as exc:
        return f"Error fetching the webpage: {exc}"
    except Exception as exc:  # noqa: BLE001
        return f"An unexpected error occurred: {exc}"
