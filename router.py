"""Query router — classifies user intent and selects specialist agents."""

from __future__ import annotations

import json
import re
from typing import TypedDict

from claude_agent_sdk import query, ClaudeAgentOptions, TextBlock


class RoutingDecision(TypedDict):
    reasoning: str
    agents: list[str]
    parallel: bool
    agent_instructions: dict[str, str]


VALID_AGENTS = {"web_researcher", "summarizer", "fact_checker"}

ROUTER_PROMPT = """You are a query router. Analyze the user query and decide
which specialist agents should handle it.

Available agents:
1. "web_researcher" - searches the web for information
2. "summarizer" - condenses text into concise summaries
3. "fact_checker" - verifies claims with evidence

Routing rules:
- General questions -> ["web_researcher", "summarizer"], parallel: false
- Verification requests -> ["fact_checker"], parallel: false
- Research requests -> ["web_researcher", "summarizer"], parallel: false
- Complex multi-faceted questions -> ["web_researcher", "fact_checker"], parallel: true

Respond with ONLY valid JSON (no markdown, no code fences):
{{
    "reasoning": "why you chose these agents",
    "agents": ["agent_name"],
    "parallel": false,
    "agent_instructions": {{
        "agent_name": "specific instructions"
    }}
}}

USER QUERY: {query}"""


def _default_decision(user_query: str) -> RoutingDecision:
    """Return a safe fallback routing decision."""
    return {
        "reasoning": "Fallback: routing failed, using default",
        "agents": ["web_researcher"],
        "parallel": False,
        "agent_instructions": {"web_researcher": user_query},
    }


def _parse_response(text: str) -> dict | None:
    """Try to extract valid JSON from the response, stripping fences."""
    cleaned = re.sub(r"```\w*\s*", "", text).strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        return None


def _validate_decision(raw: dict, user_query: str) -> RoutingDecision:
    """Validate structure and filter to known agent names."""
    if not isinstance(raw.get("agents"), list):
        return _default_decision(user_query)

    valid = [a for a in raw["agents"] if a in VALID_AGENTS]
    if not valid:
        return _default_decision(user_query)

    return {
        "reasoning": raw.get("reasoning", ""),
        "agents": valid,
        "parallel": bool(raw.get("parallel", False)),
        "agent_instructions": raw.get("agent_instructions", {}),
    }


async def route_query(user_query: str) -> RoutingDecision:
    """Classify *user_query* and return a routing decision.

    Uses Claude to determine which specialist agents should handle the
    query, whether they should run in parallel, and what instructions
    each agent receives.
    """
    if not user_query.strip():
        return _default_decision(user_query)

    prompt = ROUTER_PROMPT.format(query=user_query)
    options = ClaudeAgentOptions(max_turns=1)

    response_text = ""
    async for event in query(prompt=prompt, options=options):
        if hasattr(event, "content"):
            for block in event.content:
                if isinstance(block, TextBlock):
                    response_text = block.text
        if hasattr(event, "result") and event.result:
            response_text = event.result

    parsed = _parse_response(response_text)
    if parsed is None:
        print(f"  [Router] warning: invalid JSON, using default routing")
        return _default_decision(user_query)

    return _validate_decision(parsed, user_query)
