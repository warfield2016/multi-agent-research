"""Fact-checking specialist agent."""

from .base import BaseAgent
from tools.schemas import RESEARCH_TOOLS


class FactCheckerAgent(BaseAgent):
    """Verifies claims by cross-referencing multiple sources."""

    SYSTEM_PROMPT = (
        "You are a fact-checking specialist. Verify claims by searching "
        "for evidence from multiple sources.\n\n"
        "Workflow:\n"
        "1. Break the claim into verifiable sub-claims.\n"
        "2. Search for supporting evidence.\n"
        "3. Search for contradicting evidence.\n"
        "4. Read the most authoritative sources.\n"
        "5. Weigh the evidence and provide a verdict.\n\n"
        "Output format:\n"
        "- Claim being checked\n"
        "- Evidence for / against\n"
        "- Sources consulted\n"
        "- Verdict: TRUE / FALSE / PARTIALLY TRUE / UNVERIFIABLE\n"
        "- Confidence: HIGH / MEDIUM / LOW\n"
        "- Brief reasoning"
    )

    def __init__(self) -> None:
        super().__init__(
            name="FactChecker",
            system_prompt=self.SYSTEM_PROMPT,
            tools=RESEARCH_TOOLS,
            max_turns=5,
        )
