"""Tool implementations that execute when Claude calls a tool."""

from __future__ import annotations

import json
import httpx


async def web_search(query: str, num_results: int = 3) -> str:
    """Simulate a web search and return JSON-formatted results.

    In production, replace this with a real search API (Google, Bing, Brave, etc.).
    Simulated results let you develop and test the orchestration layer
    without needing external API keys.
    """
    results = [
        {
            "title": f"Result {i + 1} for: {query}",
            "url": f"https://example.com/article-{i + 1}",
            "snippet": (
                f"Simulated search result about '{query}'. "
                f"Result #{i + 1} of {num_results}."
            ),
        }
        for i in range(num_results)
    ]
    return json.dumps(results, indent=2)


async def extract_content(url: str, max_length: int = 2000) -> str:
    """Fetch and return the text content of a URL."""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(url, follow_redirects=True)
            response.raise_for_status()
            return response.text[:max_length]
    except httpx.HTTPStatusError as exc:
        return f"Error: HTTP {exc.response.status_code} when fetching {url}"
    except httpx.RequestError:
        return f"Error: could not connect to {url}"
    except Exception as exc:
        return f"Error: {exc}"


TOOL_FUNCTIONS: dict[str, object] = {
    "web_search": web_search,
    "extract_content": extract_content,
}


async def execute_tool(tool_name: str, tool_input: dict) -> str:
    """Dispatch a tool call by name and return the result string.

    Unknown tool names and execution errors are returned as error strings
    so the model can decide how to proceed rather than crashing the loop.
    """
    func = TOOL_FUNCTIONS.get(tool_name)
    if func is None:
        return f"Error: unknown tool '{tool_name}'"

    try:
        return await func(**tool_input)
    except TypeError as exc:
        return f"Error: invalid arguments for '{tool_name}' — {exc}"
    except Exception as exc:
        return f"Error: '{tool_name}' failed — {exc}"
