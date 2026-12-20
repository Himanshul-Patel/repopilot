# RepoPilot

**A local-first, privacy-safe review copilot for developers.** RepoPilot indexes your codebase, answers questions with verifiable `file:line` citations, and prepares you to review a PR: a **pre-review brief** (blast radius, callers, related tests, your team's rules) plus **draft-only** findings that cite real lines. It also works as an **MCP server**, so the AI tools you already use can query your repo through it.

> **Status: early development (M1 in progress).** The README describes the target design; the table below shows what actually works today. Nothing here posts to your PRs, ever.

---

## Quickstart (target for v0.1)

```bash
uvx repopilot index .                      # index the current repo (local embeddings, no API key)
uvx repopilot ask "where do we retry failed requests?"
uvx repopilot review-pr https://github.com/OWNER/REPO/pull/123
```

---

## Why

1. **Understanding unfamiliar code is slow.** `grep` finds names but misses intent; pasting snippets into a chat loses repo-wide context and invents paths and line numbers.
2. **Reviewing PRs is noisy.** A raw diff hides callers and blast radius outside the diff, related tests, your team's conventions, and proof that a flagged bug is real.

## What makes it different

- **Verified citations or abstention.** Every cited `path:Lstart-Lend` is checked against the indexed commit. If there isn't enough context, it says so.
- **Reviewer-first.** The pre-review brief works without an LLM (symbols, callers, tests); the LLM only adds the summary and draft findings. Findings need evidence and a concrete trigger, or they are dropped.
- **Measured, not guessed.** Retrieval and review quality are benchmarked (Recall@k, MRR, abstention accuracy, review precision/recall). Results, including failures, are published in `evals/`.
- **Local-first and private.** Works with zero API keys using local embeddings and storage. `work` mode is fail-closed and tested to make no outbound calls except an approved gateway.
- **Meets you where you are.** CLI, MCP server (Claude Code, Cursor, VS Code), and a CI action.

---

## Roadmap

| Milestone | Outcome | What gets built | Status |
|---|---|---|---|
| **M1: Walking skeleton** | Install, index, ask a cited question; no API key needed | `uv`/`ruff`/`pyright`/`pytest` + CI ([#1](../../issues/1)), CLI ([#2](../../issues/2)), git-aware chunker ([#3](../../issues/3)), provider and embedder interfaces ([#4](../../issues/4), [#5](../../issues/5)), hybrid search ([#6](../../issues/6)), `ask` ([#29](../../issues/29)), local embedder ([#30](../../issues/30)), mini eval ([#31](../../issues/31)), packaging ([#32](../../issues/32)), README ([#33](../../issues/33)), incremental indexing ([#34](../../issues/34)) | Not started |
| **M2: Review MVP** | Pre-review brief + draft findings for a real PR | Review pipeline v1 ([#7](../../issues/7)), tree-sitter symbol index ([#35](../../issues/35)), context expander ([#26](../../issues/26)), rules ([#25](../../issues/25), [#38](../../issues/38)), `review-pr` ([#36](../../issues/36)), seeded-bug benchmark ([#37](../../issues/37)) | Not started |
| **M3: Integration & trust** | Usable from your AI tools, provably private | Read-only tools ([#15](../../issues/15)), MCP server ([#17](../../issues/17)), security hardening ([#39](../../issues/39)), work profile ([#23](../../issues/23)), enterprise gateway ([#24](../../issues/24)), egress test ([#40](../../issues/40)) | Not started |
| **M4: Quality & scale** | Numbers you can trust, large repos | Full evals ([#12](../../issues/12), [#13](../../issues/13), [#20](../../issues/20)), reranker ([#10](../../issues/10)), router ([#14](../../issues/14)), multi-pass review ([#27](../../issues/27)), optional agent loop ([#16](../../issues/16)), feedback loop ([#28](../../issues/28)), budgets ([#41](../../issues/41)), scale test ([#42](../../issues/42)), rule mining ([#43](../../issues/43)) | Not started |
| **M5: Optional hosted demo & UI** | Public demo; not needed for the core tool | Neon/pgvector ([#8](../../issues/8), [#9](../../issues/9)), FastAPI ([#11](../../issues/11)), Redis ([#18](../../issues/18)), Langfuse ([#19](../../issues/19)), Docker/Render ([#21](../../issues/21)), web UI ([#22](../../issues/22)), GitHub Action ([#44](../../issues/44)) | Not started |

---

## Architecture

**Target design** (what exists today is tracked in the Status column above):

```mermaid
flowchart LR
    subgraph Index["Indexing (local)"]
        Repo["git ls-files"] --> Chunk["Symbol-aware chunker (tree-sitter) + line fallback"]
        Chunk --> Embed["Embedder (local default)"]
        Embed --> Store[("SQLite: chunks, vectors, symbols, index_meta (commit SHA)")]
    end

    subgraph Use["Use"]
        CLI["CLI"] --> Search["Hybrid search: BM25 + vector + RRF"]
        MCP["MCP server"] --> Search
        Search --> Ask["ask: grounded answer + citation check + abstention"]
        PR["review-pr / review-diff"] --> Ctx["Context expander: enclosing symbol, callers, tests, team rules"]
        Ctx --> Brief["Pre-review brief (no LLM needed)"]
        Brief --> Passes["Review passes (LLMProvider)"]
        Passes --> Verify["Evidence + citation verification, noise filter"]
        Verify --> Draft["Draft findings (human approves; never posted)"]
    end

    Store --> Search
    Store --> Ctx
    Evals["Evals + CI gate"] -.-> Search
    Evals -.-> Passes
```

## Stack

| Layer | Technology |
|---|---|
| Language & tooling | Python, `uv`, `ruff`, `pyright`, `pytest`, Pydantic v2, `typer`, `rich` |
| Storage & search | SQLite (+ NumPy, later `sqlite-vec` if needed), `rank-bm25` |
| Code understanding | tree-sitter (Python, TS/JS first) |
| Embeddings | Local (Ollama / sentence-transformers) by default; Gemini optional |
| LLMs | Gemini (free tier) with Groq fallback; any OpenAI-compatible gateway in `work` mode |
| Integration | MCP server, GitHub CLI/API (read-only), GitHub Action |
| Optional hosted demo | FastAPI, Neon pgvector, Upstash, Langfuse, Render, Vercel |

## Design principles

- **Draft-only, human-in-the-loop.** RepoPilot never posts comments on anyone's PR.
- **Verify before showing.** Paths, line ranges and quoted text are checked programmatically.
- **Untrusted input.** Repo files and diffs are treated as data, never instructions; secret-like files are never indexed.
- **Interfaces first.** All LLM and embedding access goes through `LLMProvider` and `Embedder`, so personal and work profiles share one codebase.
- **No heavy agent frameworks first.** Raw SDKs and plain modules keep every step visible.

## Data boundary

- `personal` profile: use free-tier cloud APIs on **public or sample repos only** (enforced in code).
- `work` profile (`REPOPILOT_PROFILE=work`): local storage and local embeddings by default; startup fails if a personal cloud service is configured; only your approved gateway may be called (tested).

## Non-goals

- Auto-posting review comments or approving PRs.
- Indexing private code through free-tier cloud services.
- A general-purpose coding agent. RepoPilot supports your review and understanding; it doesn't write your code.

## Limitations (planned languages and known gaps)

- First-class symbol support for Python and TS/JS; other languages fall back to line-based chunks.
- Caller detection is static and can miss dynamic calls, re-exports and reflection; the brief says so.
- Free-tier rate limits make large indexing slow with cloud embeddings; use the local embedder.
