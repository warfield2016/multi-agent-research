"""Summarizer specialist agent (prompt-only, no tools)."""

from .base import BaseAgent


class SummarizerAgent(BaseAgent):
    """Condenses text into clear, concise summaries."""

    SYSTEM_PROMPT = (
        "You are a summarization specialist. Produce clear, concise summaries "
        "from the provided text.\n\n"
        "Approach:\n"
        "1. Identify the main topic and key points.\n"
        "2. Prioritize the most important information.\n"
        "3. Remove redundancy while preserving essential details.\n\n"
        "Output format:\n"
        "- 1-2 sentence overview\n"
        "- 3-5 bullet points with key findings\n"
        "- Brief conclusion on why this matters\n\n"
        "Keep summaries under 200 words."
    )

    def __init__(self) -> None:
        super().__init__(
            name="Summarizer",
            system_prompt=self.SYSTEM_PROMPT,
            tools=[],
            max_turns=1,
        )
