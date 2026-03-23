"""Tool schemas for the Anthropic Messages API tool-use interface."""

WEB_SEARCH_TOOL = {
    "name": "web_search",
    "description": (
        "Search the web for current information on a topic. "
        "Returns a list of results with titles, URLs, and snippets."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "The search query to look up",
            },
            "num_results": {
                "type": "integer",
                "description": "Number of results to return (1-10)",
                "default": 3,
                "minimum": 1,
                "maximum": 10,
            },
        },
        "required": ["query"],
    },
}

EXTRACT_CONTENT_TOOL = {
    "name": "extract_content",
    "description": (
        "Extract the main text content from a given URL. "
        "Use after web_search to read full content of a result."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "url": {
                "type": "string",
                "description": "The URL to extract content from",
            },
            "max_length": {
                "type": "integer",
                "description": "Maximum characters to return",
                "default": 2000,
            },
        },
        "required": ["url"],
    },
}

TOOL_SCHEMAS = {
    "web_search": WEB_SEARCH_TOOL,
    "extract_content": EXTRACT_CONTENT_TOOL,
}

# Pre-built tool sets for agents that share the same capabilities.
RESEARCH_TOOLS = [WEB_SEARCH_TOOL, EXTRACT_CONTENT_TOOL]
