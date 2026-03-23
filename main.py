"""Multi-Agent Research Assistant — interactive CLI entry point."""

import asyncio
from router import route_query
from orchestrator import orchestrate


BANNER = """\
Multi-Agent Research Assistant
==============================
Routes your queries to specialist agents (web researcher,
summarizer, fact checker) that work together to deliver
structured answers.

Example queries:
  "What is quantum computing?"          -> research + summarize
  "Is Python the most popular language?" -> fact check
  "Summarize recent AI developments"    -> research + summarize

Type 'quit' to exit.
"""


async def main() -> None:
    print(BANNER)

    while True:
        try:
            query_text = input("Query: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye.")
            break

        if not query_text:
            continue
        if query_text.lower() in ("quit", "exit", "q"):
            print("Bye.")
            break

        print(f"\nProcessing: '{query_text}'\n")

        try:
            routing = await route_query(query_text)
            result = await orchestrate(routing, query_text)
            print(f"\n{result}\n")
        except Exception as exc:
            print(f"\nError: {exc}\n")


if __name__ == "__main__":
    asyncio.run(main())
