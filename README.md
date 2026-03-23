# Multi-Agent Research Assistant

A Python application that routes natural-language queries to specialized AI agents — a web researcher, a summarizer, and a fact checker — and merges their outputs into a single structured response.

Built on the [Claude Agent SDK](https://github.com/anthropics/claude-agent-sdk-python), it works with your existing Claude Max or Pro subscription so you don't need a separate API billing account.

## Why this exists

Large language models are powerful on their own, but many real-world tasks benefit from splitting the work across focused specialists rather than asking one model to do everything at once.  This project demonstrates a practical **router → orchestrator → specialist** pattern:

- **Router** — A lightweight Claude call that classifies the user's intent and decides which agents to invoke and whether they should run concurrently or in sequence.
- **Orchestrator** — Dispatches the selected agents, manages parallel execution with `asyncio.gather`, handles failures gracefully, and merges results.
- **Specialists** — Each agent has a narrow system prompt and (optionally) scoped tool access, so it stays focused on one job.

The same architecture applies to customer-support bots, internal knowledge assistants, automated research pipelines, and any workflow where you want deterministic routing over free-form LLM output.

## Architecture

```
User Query
    |
    v
+----------+
|  Router  |  Classifies intent, picks agent(s), chooses parallel vs sequential
+----+-----+
     |
     +------------------+-----------------+
     v                  v                 v
+-----------+   +-----------+   +-----------+
|   Web     |   |           |   |   Fact    |
| Researcher|   | Summarizer|   |  Checker  |
+-----------+   +-----------+   +-----------+
     |                  |                 |
     +------------------+-----------------+
                        |
                        v
                 Merged Response
```

**Parallel mode** — independent agents run concurrently (`asyncio.gather` with `return_exceptions=True`) so total latency equals the slowest agent, not the sum.

**Sequential mode** — each agent's output feeds into the next as context, forming a pipeline (e.g., research first, then summarize).

## Installation

```bash
git clone https://github.com/<your-username>/multi-agent-research.git
cd multi-agent-research
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Authentication

This project uses the Claude Agent SDK, which authenticates through Claude Code.  If you have a Claude Max or Pro subscription and Claude Code installed, it works out of the box — no API key required.

If you prefer API-key billing, set `ANTHROPIC_API_KEY` in your environment and swap the SDK calls for raw `anthropic.AsyncAnthropic` calls (see the Anthropic SDK docs).

## Usage

```bash
source .venv/bin/activate
python3 main.py
```

You'll see an interactive prompt:

```
Query: What is quantum computing?

  Routing: ['web_researcher', 'summarizer'] (sequential)
  Reason:  General knowledge question — research then summarize

  [WebResearcher] starting...
  [WebResearcher] done
  [Summarizer] starting...
  [Summarizer] done

Agents: web_researcher, summarizer
Reason: General knowledge question — research then summarize

--- Web Researcher ---
<detailed research output>

--- Summarizer ---
<concise summary>
```

### Example routing patterns

| Query | Agents | Mode |
|-------|--------|------|
| "What is quantum computing?" | web_researcher → summarizer | sequential |
| "Is Python the most popular language?" | fact_checker | single |
| "Research and summarize AI developments" | web_researcher + summarizer | sequential |
| "Compare React vs Vue and verify claims" | web_researcher + fact_checker | parallel |

## Configuration

Edit `config.py`:

```python
MODEL_NAME = "claude-sonnet-4-6"   # model used by all agents
MAX_TOKENS = 4096                  # max tokens per response
```

Each agent also has a `max_turns` parameter controlling how many agentic iterations it can perform:

| Agent | max_turns | Why |
|-------|-----------|-----|
| WebResearcher | 5 | May need multiple search + extract cycles |
| FactChecker | 5 | Cross-references several sources |
| Summarizer | 1 | No tools — single pass is sufficient |

## Project structure

```
multi-agent-research/
├── main.py                  # Interactive CLI entry point
├── config.py                # Model and runtime settings
├── router.py                # Query classification and agent selection
├── orchestrator.py          # Parallel / sequential dispatch + result merging
├── agents/
│   ├── __init__.py
│   ├── base.py              # Shared base class with Agent SDK loop
│   ├── web_researcher.py    # Web search specialist
│   ├── summarizer.py        # Text summarization (no tools)
│   └── fact_checker.py      # Claim verification specialist
├── tools/
│   ├── __init__.py
│   ├── schemas.py           # Tool definitions (JSON Schema format)
│   └── implementations.py   # Tool execution functions
├── requirements.txt
└── .gitignore
```

## Adding a new agent

1. Create `agents/my_agent.py` with a class that extends `BaseAgent`:

```python
from .base import BaseAgent

class MyAgent(BaseAgent):
    SYSTEM_PROMPT = "You are a specialist in ..."

    def __init__(self):
        super().__init__(
            name="MyAgent",
            system_prompt=self.SYSTEM_PROMPT,
            tools=[],       # or pass tool schemas
            max_turns=3,
        )
```

2. Register it in `agents/__init__.py`:

```python
from .my_agent import MyAgent
```

3. Add it to `AGENT_REGISTRY` in `orchestrator.py`:

```python
AGENT_REGISTRY["my_agent"] = MyAgent
```

4. Update `VALID_AGENTS` and the routing prompt in `router.py` so the router knows about it.

## License

MIT
