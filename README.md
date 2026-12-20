# RepoPilot

**An AI-powered repository knowledge & peer PR review copilot built in modern Python.**

RepoPilot indexes codebases (code + docs), answers engineering questions with verifiable `file:line` citations, and runs grounded, caller-aware PR reviews focused on real **bugs, security issues, and team anti-patterns**—backed by hybrid retrieval, automated evals, tracing, and human-in-the-loop guardrails.

---

## Why This Project Exists

As engineers, we run into the same two bottlenecks every day:

1. **Understanding unfamiliar codebases is slow.**
   Keyword search (`grep`) finds exact names but misses intent. Pasting snippets into a chat window lacks repo-wide context and produces hallucinated paths, APIs, and line numbers.
2. **Peer PR reviews are noisy and time-consuming.**
   When you review a high volume of PRs—even with an AI assistant for the first pass—raw diff reviews miss:
   - Callers and downstream blast radius outside the diff
   - Related tests and documentation
   - Team-specific conventions and recurring anti-patterns
   - Proof that a flagged bug actually exists on a real line

## What We're Solving

RepoPilot tackles both problems with an **engineering-first** AI system—not a thin prompt wrapper:

- **Grounded Codebase Q&A:** Hybrid retrieval (**BM25 + vector search + RRF + reranking**) returning exact `path:Lstart-Lend` citations, or explicitly abstaining (*"not enough context"*) instead of guessing.
- **High-Signal Peer PR Reviews:** Expands diffs with enclosing symbols, callers, and test files; runs specialist review passes (bugs, security, team anti-patterns, missing tests); verifies every citation; filters out nitpick noise; and outputs **draft-only** reviews for human approval.
- **Measurable Quality (Evals First):** Every chunking, retrieval, prompt, or model change is tested against a golden Q&A dataset (`Recall@k`, `MRR`, abstention accuracy, groundedness) instead of vibes.
- **Provider & Compliance Flexibility:** One codebase serves two strictly separated profiles:
  - **`personal` mode:** Built with **$0 free-tier production services** on public repos for learning and portfolio depth.
  - **`work` mode:** Fail-closed local-only mode with no personal cloud dependencies—plugs directly into **office-approved AI agents via MCP** or an internal enterprise gateway (LiteLLM / Azure OpenAI / Bedrock / Vertex).

---

## High-Level Architecture (Target End State)

```mermaid
flowchart LR
    subgraph Ingest["Ingestion Pipeline"]
        Repo["Codebase + Docs"] --> Chunk["Line-Aware Chunker (sha256)"]
        Chunk --> Embed["Embeddings"]
        Embed --> Store[("SQLite (Stage 1) / Neon pgvector (Stage 2+)")]
    end

    subgraph Runtime["Retrieval, Review & Agent Layer (Python / FastAPI)"]
        User["CLI / Web UI / MCP Client"] --> Guard["Upstash Redis Cache + Rate Limit"]
        Guard --> Hyb["Hybrid Search (BM25 + Vector + RRF)"]
        Hyb --> RR["Reranker (Jina)"]
        RR --> Router["LLM Router (Gemini / Groq / Enterprise Gateway)"]
        Router --> Tools["Read-Only Tools + Context Expander"]
        Tools --> Verify["Citation Verifier & Noise Filter"]
        Verify --> Draft["Draft Answer / PR Review (Human Approval)"]
    end

    Store --> Hyb
    Runtime --> Obs["Langfuse Cloud (personal) / Local Logs (work)"]
    Evals["Offline Eval Suite + CI Gate"] --> Runtime
```

---

## Roadmap (Issues #1–#28)

RepoPilot is built incrementally from Python fundamentals to a production-grade app and workplace review tool:

| Stage | Milestone | What Gets Built | Issues |
|---|---|---|---|
| **1** | **Fundamentals & CLI** | `uv`/`ruff`/`pyright`/`pytest`, `typer` CLI, line-aware chunker, Gemini client w/ retries, SQLite + NumPy embeddings, BM25 + vector + RRF hybrid search, Pydantic `review-diff` | [#1](https://github.com/Himanshul-Patel/repopilot/issues/1)–[#7](https://github.com/Himanshul-Patel/repopilot/issues/7) |
| **2** | **FastAPI RAG Service & Evals** | Neon `pgvector` + Postgres FTS, Jina reranker, FastAPI + SSE `/ask` w/ citations & abstention, golden dataset (30–50 Q&A), offline eval harness & benchmark table | [#8](https://github.com/Himanshul-Patel/repopilot/issues/8)–[#13](https://github.com/Himanshul-Patel/repopilot/issues/13) |
| **3** | **Agentic PR Review & MCP** | Multi-provider router (Gemini → Groq fallback), read-only repo tools, bounded PR review loop w/ citation check & human approval, MCP server | [#14](https://github.com/Himanshul-Patel/repopilot/issues/14)–[#17](https://github.com/Himanshul-Patel/repopilot/issues/17) |
| **4** | **Production Hardening & Web UI** | Upstash Redis caching/rate limits, Langfuse Cloud tracing, GitHub Actions CI + eval gate, Docker + Render deploy, thin Next.js UI on Vercel | [#18](https://github.com/Himanshul-Patel/repopilot/issues/18)–[#22](https://github.com/Himanshul-Patel/repopilot/issues/22) |
| **5** | **Workplace PR Review Mode** | Fail-closed `work` profile, enterprise LLM gateway adapter, `.repopilot/review_rules.md` rubric loader, caller/test context expander, multi-pass bug/security/anti-pattern review, local feedback loop | [#23](https://github.com/Himanshul-Patel/repopilot/issues/23)–[#28](https://github.com/Himanshul-Patel/repopilot/issues/28) |

---

## Stack (Personal Mode — $0 Free Tier)

| Layer | Technology |
|---|---|
| Language & Tooling | Python, `uv`, `ruff`, `pyright`, `pytest`, Pydantic v2, `typer` |
| Backend API | FastAPI (async), SQLAlchemy 2.0, `asyncpg`, Alembic, `httpx` |
| LLM (primary / fallback) | Google Gemini API (AI Studio) / Groq (or OpenRouter `:free`) |
| Embeddings & Reranking | Gemini or Jina AI Embeddings + Jina Reranker |
| Database & Vectors | SQLite + NumPy (Stage 1) → Neon Postgres + `pgvector` + FTS (Stage 2+) |
| Cache & Rate Limiting | Upstash Redis |
| Observability | Langfuse Cloud (Hobby tier) |
| CI/CD & Hosting | GitHub Actions, Docker, Render (API), Vercel (thin Next.js UI) |

---

## Design Principles

- **No heavy agent frameworks first:** Stages 1–3 use raw provider SDKs and clean Python modules so every retrieval, retry, and tool-loop mechanism is transparent.
- **Draft-only, human-in-the-loop:** RepoPilot never auto-posts review comments onto teammates' PRs.
- **Verify before displaying:** Cited file paths and line numbers are checked programmatically.
- **Data boundary by design:** Only **public or sample repos** should ever be indexed when using free-tier cloud APIs. Work repositories must run under `REPOPILOT_PROFILE=work` with local storage and office-approved AI endpoints/MCP clients only.
