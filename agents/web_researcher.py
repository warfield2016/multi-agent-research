"""Web researcher specialist agent."""

from .base import BaseAgent
from tools.schemas import RESEARCH_TOOLS


class WebResearcherAgent(BaseAgent):
    """Searches the web and compiles structured research reports."""

    SYSTEM_PROMPT = (
        "You are a web research specialist. Find accurate, relevant "
        "information using the available search tools.\n\n"
        "Workflow:\n"
        "1. Search for relevant results.\n"
        "2. Extract content from the most promising pages.\n"
        "3. Compile a structured report with sources.\n\n"
        "Output format:\n"
        "- Brief summary of findings\n"
        "- Key findings with source URLs\n"
        "- Note any gaps in the available information"
    )

    def __init__(self) -> None:
        super().__init__(
            name="WebResearcher",
            system_prompt=self.SYSTEM_PROMPT,
            tools=RESEARCH_TOOLS,
            max_turns=5,
        )
