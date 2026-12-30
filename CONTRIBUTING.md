# Contributing

Thanks for contributing to RepoPilot!

## Local Setup

Requires [uv](https://docs.astral.sh/uv/) and Python 3.12+.

```bash
uv sync
```

## Checks (must pass in CI)

```bash
uv run ruff check .
uv run ruff format --check .
uv run pyright
uv run pytest
```

To auto-format before committing:

```bash
uv run ruff format .
```

## Workflow

- Work on a feature branch off `master` (e.g., `feat/2-cli-skeleton`).
- Keep changes small and tied to an open issue.
- Never commit `.env`, secrets, or local index files (`.repopilot/`, `*.db`).
- Only use public or sample repositories when testing with free-tier cloud APIs.
