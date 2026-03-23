"""Base agent class with the Agent SDK agentic loop."""

from __future__ import annotations

import json
from claude_agent_sdk import query, ClaudeAgentOptions, TextBlock
from config import MODEL_NAME, MAX_TOKENS


class BaseAgent:
    """Shared base for all specialist agents.

    Each subclass provides a system prompt, an optional tool list, and a
    ``max_turns`` value that controls how many agentic iterations the
    Agent SDK will run before returning.
    """

    def __init__(
        self,
        name: str,
        system_prompt: str,
        tools: list[dict] | None = None,
        max_turns: int = 3,
    ) -> None:
        self.name = name
        self.system_prompt = system_prompt
        self.tools = tools or []
        self.max_turns = max_turns

    async def run(self, user_message: str) -> str:
        """Send *user_message* through the agent and return the final text."""
        print(f"  [{self.name}] starting...")

        prompt = f"INSTRUCTIONS:\n{self.system_prompt}\n\nUSER QUERY:\n{user_message}"

        if self.tools:
            tool_desc = json.dumps(self.tools, indent=2)
            prompt += (
                f"\n\nAVAILABLE TOOLS:\n{tool_desc}\n\n"
                "Since these are simulated tools, describe what you would do "
                "with each tool and provide your best analysis based on your knowledge."
            )

        options = ClaudeAgentOptions(max_turns=self.max_turns)

        final_text = ""
        async for event in query(prompt=prompt, options=options):
            if hasattr(event, "content"):
                for block in event.content:
                    if isinstance(block, TextBlock):
                        final_text = block.text
            if hasattr(event, "result") and event.result:
                final_text = event.result

        print(f"  [{self.name}] done")
        return final_text
