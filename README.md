# Agentic Test Lab: Python + LangGraph

A Python application demonstrating an **agentic software testing workflow**.

The LangGraph nodes are **Planner -> Executor -> Analyzer -> Reporter**. The planner selects from a safe allowlisted test catalog; the executor runs real Python functions; the analyzer identifies failing cases; and the reporter writes a Markdown report. The sample shopping cart contains an **intentional percentage-discount defect** to demonstrate detection.

## Setup (Python 3.11+)

```bash
python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows PowerShell:
# .venv\\Scripts\\Activate.ps1
python -m pip install -r requirements.txt
python -m agentic_test_lab.cli --output test_report.md
python -m pytest -q
```

No API key is needed for the default deterministic demo. For optional LLM-assisted planning:

```bash
# macOS/Linux; use environment variables or load .env with your preferred shell tooling
export OPENAI_API_KEY='your-key'
export USE_LLM=1
python -m agentic_test_lab.cli
```

Optional `.env.example` is a template; it is not loaded automatically. Never commit a real API key.

## Project structure

- `agentic_test_lab/graph.py`: LangGraph state, nodes, and edges
- `agentic_test_lab/cases.py`: predefined safe test tools
- `agentic_test_lab/cli.py`: CLI entry point
- `sample_app/cart.py`: intentionally buggy app under test
- `tests/test_cases.py`: regression tests for the agent workflow

## Architecture

```text
Requirement
    |
    v
Planner (rule-based or optional LLM selection)
    |
    v
Executor (allowlisted Python test cases)
    |
    v
Analyzer (failure classification)
    |
    v
Reporter (Markdown report)
```

## Suggested extensions

1. Add a Streamlit UI and display node-by-node progress.
2. Add GitHub issue creation behind an explicit approval step.
3. Add Playwright browser tests against a local demo website.
4. Compare test coverage, defect-detection rate, and execution time across planner strategies.
5. Introduce LangGraph checkpointing and human-in-the-loop review.

## Limitations

This is a runnable educational starter, not a general-purpose autonomous tester. LLM planning selects existing tests, rather than writing arbitrary executable code. The diagnosis uses transparent rules. No files are modified automatically and no issues are submitted externally.

## Reference

LangGraph Graph API: https://docs.langchain.com/oss/python/langgraph/graph-api
