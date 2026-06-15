# Architecture

## System Overview

```
┌──────────────────────────────────────────────────────────────┐
│  Browser (ReactJS + Vite)                                    │
│  - Session form, progress tracker, report viewer, chat UI    │
│  - Polls /api/workflow/{session_id}/progress every 5 seconds │
└────────────────────────┬─────────────────────────────────────┘
                         │ HTTP (REST)
                         ▼
┌──────────────────────────────────────────────────────────────┐
│  FastAPI Backend                                             │
│  Routes: /sessions  /workflow  /chat                         │
│  - Creates sessions, triggers workflow, serves chat          │
└───────────┬──────────────────────────────┬───────────────────┘
            │ LangGraph invoke             │ SQLAlchemy
            ▼                              ▼
┌───────────────────────┐    ┌─────────────────────────────────┐
│  LangGraph Workflow   │    │  SQLite DB (research_copilot.db)│
│  5-node pipeline      │    │  sessions, workflow_steps,      │
│  (see below)          │    │  reports, chat_messages         │
└───────────────────────┘    └─────────────────────────────────┘
```

---

## LangGraph Workflow

The workflow runs as a background task. Each node writes its output to shared state and to the `workflow_steps` table so the frontend can show live progress.

```
planner → researcher → analyzer → quality_check
                ↑                       │
                └── retry (max 2 times)─┘
                                        │
                                 report_generator → END
```

### Nodes

**planner** (`claude-haiku-4-5-20251001`)
Takes the company name, website, and objective. Returns a JSON array of 6–8 specific research questions. Uses the fast model since this is a lightweight planning task. Falls back to a generic 5-question plan if the LLM call fails.

**researcher** (no LLM)
Fetches the company homepage with an HTTP GET, then runs parallel DuckDuckGo web searches — one per question in `plan` — using Python `ThreadPoolExecutor`. Results are stored as a list of `{focus_area, source, content}` blocks in `raw_findings`. On retry, the quality checker's feedback is appended as an extra block so the analyzer knows what to fix.

**analyzer** (`claude-sonnet-4-6`)
The main intelligence node. Calls the heavy model with all raw findings (capped at 3,000 chars per block, 18,000 chars total). Returns a single JSON object covering all nine report sections. Includes a JSON salvage routine for truncated responses. Output goes into both `state["analysis"]` and is used directly as the final report.

**quality_check** (`claude-haiku-4-5-20251001`)
Scores the analysis 0–10. Fails only in clear-cut cases: overview under 30 words for a well-known company, fewer than 3 discovery questions, or a completely generic outreach paragraph. If `retry_count` already equals `max_researcher_retries` (2), it force-passes to avoid an infinite loop. `retry_count` is incremented here in the node, not in the routing function — LangGraph only persists state returned from nodes.

**report_generator** (no LLM)
Zero-cost pass-through. Copies `state["analysis"]` → `state["report"]`. Exists as a separate node to keep the graph structure clean and show a distinct step in the progress UI.

### Retry / Routing Logic

After `quality_check`, the `should_retry_research` function reads `quality_passed` and `retry_count`:
- If `quality_passed` is false and `retry_count ≤ max_researcher_retries` → routes back to **researcher**
- Otherwise → routes forward to **report_generator**

Maximum retries is 2. Worst-case node sequence: `planner + (researcher + analyzer + quality_check) × 3 + report_generator` = 11 nodes. `recursion_limit` is set to 20 for headroom.

---

## Shared State (`WorkflowState`)

One `TypedDict` flows through every node. All fields are `Optional` so partial runs can be inspected.

| Field | Set by | Purpose |
|---|---|---|
| `session_id` | workflow entry | ties state to DB session |
| `inputs` | workflow entry | `{company_name, website, objective}` |
| `plan` | planner | list of research questions |
| `raw_findings` | researcher | list of `{focus_area, source, content}` dicts |
| `analysis` | analyzer | final 9-section report dict |
| `quality_feedback` | quality_check | what to improve on retry |
| `quality_passed` | quality_check | routing decision flag |
| `retry_count` | quality_check | how many researcher retries have run |
| `report` | report_generator | copy of `analysis` — consumed by the API |
| `errors` | any node | append-only list of `{node, error}` dicts |
| `current_step` | each node | written at node entry for step tracking |

---

## Database Tables

**sessions** — one row per research request. Columns: `id` (UUID), `company_name`, `website`, `objective`, `status` (pending / running / completed / failed), `created_at`, `updated_at`.

**workflow_steps** — one row per node execution per session. Columns: `id`, `session_id`, `step_name`, `status` (pending / running / completed / failed), `output` (JSON), `error`, `started_at`, `completed_at`. Drives the live progress tracker.

**reports** — one row per completed session. Columns: `id`, `session_id` (unique), `sections` (JSON with all nine report sections), `created_at`.

**chat_messages** — one row per message. Columns: `id`, `session_id`, `role` (user / assistant), `content`, `created_at`. The chat service loads the full report as system context on every request.

---

## Frontend Progress Tracking

The `useWorkflowProgress` hook (`frontend/src/hooks/useWorkflowProgress.ts`) polls `GET /api/workflow/{session_id}/progress` every **5 seconds** while a workflow is running. The backend reads the `workflow_steps` table and returns the current status of each step. When the hook sees `session_status === 'completed'` or `'failed'`, it stops polling and triggers a session refetch to load the finished report. For sessions already complete when the page loads, the hook fetches once to show step history but never starts the interval.
