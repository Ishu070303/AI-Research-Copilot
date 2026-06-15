# Engineering Decisions

## 1. Three Major Engineering Decisions

---

### Decision 1: Two LLM models instead of one

**What was decided:** Use two different Claude models — `claude-haiku-4-5-20251001` for light tasks (planner, quality_check) and `claude-sonnet-4-6` for the heavy task (analyzer). Configured in `app/config.py` as `llm_model_fast` and `llm_model_heavy`.

**Alternatives considered:** Use only one model for every node. Use Sonnet everywhere for best quality, or Haiku everywhere to keep costs low.

**Tradeoffs:** Sonnet costs more per token and is slower. Haiku is cheaper and faster but less smart. The planner just needs to produce a JSON list of questions — Haiku is good enough. The analyzer has to read 18,000 characters of raw web text and write nine structured report sections — that needs Sonnet. Quality check only scores a JSON object, so Haiku works there too. The downside: two model names to maintain and update when models change.

---

### Decision 2: Background tasks + polling instead of WebSockets

**What was decided:** When a user starts a workflow, the backend kicks it off as a FastAPI `BackgroundTask`. The frontend polls `GET /api/workflow/{session_id}/progress` every 5 seconds (in `useWorkflowProgress.ts`) to show live step status. No WebSocket connection is used.

**Alternatives considered:** WebSockets (push updates from server to browser in real time). Server-Sent Events (SSE, one-way push stream from server).

**Tradeoffs:** Polling is simpler to build and debug. No connection state to manage on the server. Works fine when the server restarts — the frontend just keeps polling and picks up where it left off. The downside is a 5-second delay between a node finishing and the UI updating. With WebSockets, the update would be instant. For a job assignment app where workflow takes 20–60 seconds total, a 5-second lag is acceptable.

---

### Decision 3: DuckDuckGo HTML scraping instead of a paid search API

**What was decided:** The researcher node scrapes DuckDuckGo's HTML search page (`https://html.duckduckgo.com/html/`) directly using `requests` and `BeautifulSoup`. No API key needed. Up to 4 searches run in parallel via `ThreadPoolExecutor` with an 8-second timeout each.

**Alternatives considered:** Paid APIs like Serper, Brave Search, or SerpAPI — all require an account and cost money per query. Tavily (designed for LLM apps) is another option.

**Tradeoffs:** DuckDuckGo scraping is free and requires no setup, which makes the app easy to run locally. The downside is fragility — if DuckDuckGo changes their HTML structure, the scraper breaks silently (returns `[no_results]` or `[search_timeout]`). The app is also rate-limited if too many searches run at once, so searches are capped at 4. A paid API would be more reliable and structured but adds cost and a required API key.

---

## 2. Top Technical Debt Items

- **No workflow resume on server restart.** If the server crashes mid-workflow, the session stays stuck as `running`. The `workflow_service.py` code has a comment about this: a LangGraph checkpointer (like `SqliteSaver`) could save graph state after each node so the workflow could restart from where it stopped. That is not implemented.

- **LLM nodes have no real timeout.** The Anthropic client calls in planner, analyzer, and quality_check have no explicit timeout set. If the API hangs, the workflow hangs forever. The researcher's web fetches have timeouts (10s and 8s) but the LLM calls do not.

- **Dead code found and removed.** An old, unused `run_workflow()` function existed in `workflow_service.py` alongside the actual execution path, `run_workflow_streaming()`. It was never called by any route and has been removed during cleanup, but it's a reminder to periodically audit for unused code as the project evolves.

- **No test coverage for the analyzer node.** `test_workflow.py` covers the routing logic and quality_check node with mocked LLM calls. The analyzer node — the most complex and most likely to break (JSON parse, truncation handling, prompt changes) — has no unit tests.

- **SQLite in production would not scale.** SQLite has no connection pooling and struggles with concurrent writes. The config in `app/config.py` supports switching to Postgres via `DATABASE_URL`, but there is no migration tool set up (no Alembic). Moving to Postgres in a real deployment would require writing migrations from scratch.

---

## 3. Biggest Technical Risk

The biggest risk in production is the researcher node depending on DuckDuckGo HTML scraping. DuckDuckGo has no public API contract — they can change their HTML structure or block the scraper's user-agent at any time. The current code uses a hardcoded Chrome user-agent string. If DuckDuckGo starts returning empty results or blocks requests, the analyzer receives no useful content and the final report will be empty or generic. The failure mode is silent — the researcher logs `[no_results]` or `[search_timeout]` and continues, so the user gets a completed report that says "Unknown" in most sections. There is no alert or fallback data source.

---

## 4. What I Would Improve With 2 More Weeks

1. **Add tests for the analyzer node** — unit tests that mock the Anthropic client and test the JSON salvage logic with truncated responses, and an integration test that checks the full 9-section output shape.

2. **Replace DuckDuckGo scraping with a real search API** (Brave Search or Serper) — add the API key to `.env` and update `web_search.py`. This removes the biggest reliability risk and gives structured results instead of scraped HTML snippets.

3. **Add LLM call timeouts** — wrap each `client.messages.create()` call with a timeout (e.g. 60 seconds) and surface a clear error to the user if Claude takes too long, instead of hanging silently.

4. **Add LangGraph checkpointing** — use `SqliteSaver` as a checkpointer so workflows can resume after a server crash instead of restarting from scratch or staying stuck as `running`.

5. **Switch polling to Server-Sent Events (SSE)** — replace the 5-second poll interval in `useWorkflowProgress.ts` with an SSE stream from the backend. Step updates would appear instantly instead of with up to 5 seconds of delay.
