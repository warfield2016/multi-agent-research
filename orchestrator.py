"""Orchestrator — dispatches agents in parallel or sequentially and merges results."""

from __future__ import annotations

import asyncio
from typing import TYPE_CHECKING

from agents import WebResearcherAgent, SummarizerAgent, FactCheckerAgent

if TYPE_CHECKING:
    from router import RoutingDecision

AGENT_REGISTRY: dict[str, type] = {
    "web_researcher": WebResearcherAgent,
    "summarizer": SummarizerAgent,
    "fact_checker": FactCheckerAgent,
}


async def orchestrate(routing: RoutingDecision, original_query: str) -> str:
    """Execute the routing decision and return merged results.

    Agents run in parallel (``asyncio.gather``) or sequentially depending
    on the routing decision.  Parallel mode uses ``return_exceptions=True``
    so that a single agent failure does not discard results from others.
    """
    agents = routing["agents"]
    run_parallel = routing.get("parallel", False)
    instructions = routing.get("agent_instructions", {})

    mode = "parallel" if run_parallel else "sequential"
    print(f"\n  Routing: {agents} ({mode})")
    print(f"  Reason:  {routing.get('reasoning', 'n/a')}")

    if run_parallel:
        results = await _run_parallel(agents, instructions, original_query)
    else:
        results = await _run_sequential(agents, instructions, original_query)

    return _merge_results(results, routing)


async def _run_parallel(
    agent_names: list[str],
    instructions: dict[str, str],
    original_query: str,
) -> dict[str, str]:
    """Run all agents concurrently and collect their outputs."""

    async def _run_one(name: str) -> tuple[str, str]:
        agent_cls = AGENT_REGISTRY.get(name)
        if agent_cls is None:
            return name, f"Error: unknown agent '{name}'"
        agent = agent_cls()
        instruction = instructions.get(name, original_query)
        try:
            return name, await agent.run(instruction)
        except Exception as exc:
            return name, f"Error: agent '{name}' failed — {exc}"

    raw = await asyncio.gather(
        *[_run_one(n) for n in agent_names],
        return_exceptions=True,
    )

    results: dict[str, str] = {}
    for i, item in enumerate(raw):
        if isinstance(item, BaseException):
            # gather caught an unhandled exception from the coroutine
            results[agent_names[i]] = f"Error: {item}"
        else:
            name, output = item
            results[name] = output
    return results


async def _run_sequential(
    agent_names: list[str],
    instructions: dict[str, str],
    original_query: str,
    fail_fast: bool = True,
) -> dict[str, str]:
    """Run agents one after another, feeding each output to the next.

    When *fail_fast* is ``True`` (default) and an agent fails, subsequent
    agents receive only the original query — the error message is never
    passed as context to avoid cascading garbage output.
    """
    results: dict[str, str] = {}
    previous_output = ""
    previous_failed = False

    for i, name in enumerate(agent_names):
        agent_cls = AGENT_REGISTRY.get(name)
        if agent_cls is None:
            results[name] = f"Error: unknown agent '{name}'"
            continue

        agent = agent_cls()
        base_instruction = instructions.get(name, original_query)

        if i == 0 or previous_failed:
            instruction = base_instruction
        else:
            instruction = (
                f"{base_instruction}\n\n"
                f"Context from previous step:\n{previous_output}"
            )

        try:
            result = await agent.run(instruction)
            results[name] = result
            previous_output = result
            previous_failed = False
        except Exception as exc:
            results[name] = f"Error: agent '{name}' failed — {exc}"
            previous_output = ""
            previous_failed = True

    return results


def _merge_results(results: dict[str, str], routing: RoutingDecision) -> str:
    """Combine outputs from multiple agents into a single response."""
    sections = []
    for agent_name, output in results.items():
        header = agent_name.replace("_", " ").title()
        sections.append(f"--- {header} ---\n{output}")

    body = "\n\n".join(sections)
    agents_used = ", ".join(results.keys())
    reason = routing.get("reasoning", "n/a")

    return (
        f"Agents: {agents_used}\n"
        f"Reason: {reason}\n\n"
        f"{body}"
    )
