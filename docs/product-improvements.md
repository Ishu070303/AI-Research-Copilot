# Product Improvements

## 1. Weaknesses

- **Slow.** Each report takes 20–60 seconds. The researcher fetches a homepage (10s timeout), runs 4 parallel web searches (8s each), then calls Claude Sonnet with 18,000 chars of text. That is a long wait before a user sees anything useful.
- **Research depends on DuckDuckGo scraping.** DuckDuckGo has no public API. If they change their HTML or block the user-agent, the scraper returns `[no_results]` silently. The report still says "completed" but sections will say "Unknown."
- **No user accounts or login.** Anyone with the URL can create sessions. There is no way to separate one person's research from another's, set usage limits, or bill per user.
- **No way to regenerate or edit a report.** If the report quality is bad, there is no "try again" button. The user has to create a whole new session and start from scratch.
- **No export.** There is no way to download the report as a PDF, copy it to a doc, or share a link with a colleague or manager.
- **Chat does not use live data.** The chat feature answers questions using only the report that was generated at session creation time. If you ask "what did they announce last week?" the AI can only say what it found during the original research run.
- **No way to know if the report is good before reading it.** There is a quality score inside the workflow, but the user never sees it. A report can pass quality check with a score of 5 and still be mostly empty for obscure companies.

---

## 2. Top 3 Improvements (Priority Order)

1. **Replace DuckDuckGo scraping with a real search API.** This is the biggest reliability risk. Serper or Brave Search cost a few cents per search but return structured, reliable results. Every other improvement depends on having good raw data.

2. **Add a CRM integration (Salesforce / HubSpot).** Once a report is generated, the most natural next step is to attach it to a deal or contact record. Without this, users copy-paste manually, which adds friction and reduces repeat usage.

3. **Add PDF export and shareable links.** Salespeople share prep notes with managers and other reps. If the report only lives inside this app, it does not fit into the real workflow where things move through email and Slack.

---

## 3. Who Buys, Who Uses, Why They Pay

Sales managers buy this for their team. SDRs and AEs use it daily before prospect calls. The problem it solves: researching a company before a call currently takes 20–40 minutes of manual Googling, reading LinkedIn, and piecing together notes. A rep who does 5 calls a day cannot afford that time. This tool cuts prep time to under 2 minutes and produces a structured briefing with discovery questions and a ready-to-send outreach message. Managers pay because it makes reps more prepared and consistent without adding to their workload.

---

## 4. Success Metrics

- **Time saved per session** — average time a rep spent on manual research before vs. with the tool (target: cut from ~30 min to ~2 min)
- **Report usefulness rating** — % of completed reports rated 3+ stars in a simple in-app thumbs up/down (target: >75%)
- **Chat engagement rate** — % of sessions where the user sends at least one chat message (shows the report was good enough to explore further)
- **Weekly active users / repeat usage** — % of users who run more than 3 sessions per week (shows it fits into the daily workflow)
- **Cost per report** — total Anthropic API spend ÷ number of completed reports (keep this under $0.10 per report to stay profitable)

---

## 5. Four-Week AI Roadmap

**Week 1 — Fix the data layer.**
Replace DuckDuckGo HTML scraping with the Serper or Brave Search API. Update `web_search.py` to use the new API and add the key to `.env`. Run A/B tests on 20 companies to confirm report quality improves.

**Week 2 — Improve report quality and evaluation.**
Add an automated eval pipeline: after each report, score it on completeness (all 9 sections filled), specificity (no generic phrases), and discovery question quality. Use this to tune the analyzer prompt in `nodes/analyzer.py`. Raise the quality_check pass threshold.

**Week 3 — Add streaming responses.**
Stream the analyzer's output token-by-token to the frontend instead of waiting for the full JSON before showing anything. This makes the long wait feel faster. Use FastAPI's `StreamingResponse` and update the frontend to render sections as they arrive.

**Week 4 — Add company caching.**
Store the report for each company (by domain) with a 24-hour TTL. If a second rep researches the same company the same day, serve the cached report in under 1 second instead of re-running the full pipeline. This cuts API costs and wait time for popular accounts.

---

## 6. Biggest Risks

**Cost risk.** Each report makes 3 LLM calls — two to `claude-haiku-4-5-20251001` (planner, quality_check) and one to `claude-sonnet-4-6` (analyzer, up to 4,096 output tokens + ~20,000 input tokens). At current pricing, the Sonnet call alone costs roughly $0.06–$0.10. With the retry loop, the worst case is 3× that. At 1,000 reports/day, that is $60–$300/day in API costs before any infrastructure spend.

**Scaling risk.** Each workflow runs as a FastAPI `BackgroundTask` in the same Python process. With 100 concurrent users, 100 background threads are running, each holding an open HTTP connection to the Anthropic API and doing synchronous web scraping with `requests`. SQLite cannot handle concurrent writes at that level. The app would need a task queue (Celery + Redis), async HTTP calls, and Postgres before it could handle real traffic.

**Reliability risk.** The weakest link is DuckDuckGo scraping. It has no SLA, no rate limit guarantees, and returns `[no_results]` or `[search_timeout]` silently. The user sees a "completed" report with empty sections and no explanation. There is no alert, no fallback, and no way to distinguish "company has no public info" from "DuckDuckGo blocked us."

---

## 7. Feature to Remove: The quality_check Retry Loop

The quality_check node scores the report and can send the workflow back to the researcher up to 2 times if the score is low. In practice, the retry rarely helps — the researcher just fetches the same website and the same DuckDuckGo results again. If the first pass missed something, a second pass almost always misses it too. The retries add up to 30–60 more seconds of wait time and 2–3 more LLM calls. Removing the retry loop would make every report take a fixed, predictable time and cost a fixed amount. If quality is bad, the better fix is to improve the search data source and the analyzer prompt — not to retry automatically with the same bad data.

---

## 8. Feature to Add: CRM Integration (Salesforce / HubSpot)

After the report is generated, the most common next step is to attach it to a deal or contact record in the team's CRM. Right now, users copy sections manually and paste them into notes fields. A one-click "Push to CRM" button that writes the report summary, discovery questions, and outreach message to the right deal record would save 5–10 minutes per session and make adoption much higher. It also means the report is saved where the rep's manager can see it, which is a reason for managers to pay for the tool. This integration would use the Salesforce or HubSpot OAuth API — the backend adds a new `/integrations` route and the frontend shows a connect button on the report view.

---

## 9. First 90-Day Roadmap

**Month 1 — Stabilize the core flow.**
- Replace DuckDuckGo scraping with Serper or Brave Search API
- Add LLM call timeouts (60s) so the workflow cannot hang forever
- Remove the unused `run_workflow()` function in `workflow_service.py` (dead code — `run_workflow_streaming()` is the actual execution path)
- Add basic user accounts (email + password) and session ownership
- Add a "re-run" button so users can regenerate a bad report without creating a new session

**Month 2 — Improve research quality and add the key feature.**
- Ship streaming report output (render sections as they arrive, not all at once)
- Add company report caching (24-hour TTL by domain)
- Build the HubSpot integration first (larger SMB market than Salesforce), with Salesforce to follow
- Add a simple report quality rating (thumbs up/down) and use the data to improve the analyzer prompt

**Month 3 — Scale and polish.**
- Move from SQLite to Postgres, add Alembic migrations
- Move background tasks to a Celery + Redis queue so the web server is not blocked by long-running workflows
- Add PDF export and shareable read-only report links
- Add a team dashboard for managers to see all sessions and report quality trends

---

## 10. If I Owned This Product

The first thing I would change is the data source. Right now the whole product depends on DuckDuckGo HTML scraping, which can break without warning and fails silently. Everything else — report quality, user trust, retry logic — is downstream of that. I would switch to a paid search API (Serper costs ~$0.001 per search, so 4 searches per report = $0.004 extra per report) before fixing anything else. With reliable search data, the LLM has good input and the reports will be consistently useful. Without it, no amount of prompt tuning or UI polish fixes the core problem.
