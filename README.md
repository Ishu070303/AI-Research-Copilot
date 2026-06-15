# AI Research Copilot

A tool for salespeople to research a company before a meeting. You enter a company name, website, and your sales objective - the app researches the company and produces a structured briefing report. You can then chat with the AI to ask follow-up questions using the report as context.

Built with React + FastAPI + LangGraph.

---

## Live Demo

| | URL |
|---|---|
| Frontend | (https://ai-research-copilot-silk.vercel.app/)[https://ai-research-copilot-silk.vercel.app/]|
| Backend API | (https://ai-research-copilot-kglb.onrender.com)[https://ai-research-copilot-kglb.onrender.com] |

---

## Tech Stack

| Layer | What's used |
|---|---|
| Frontend | React 18, TypeScript, Vite |
| Backend | Python 3.13, FastAPI, SQLAlchemy, SQLite |
| AI Workflow | LangGraph, Anthropic SDK (claude-sonnet-4-6, claude-haiku-4-5) |

---

## Folder Structure

```
zylabsAI/
├── frontend/    # React app (Vite, TypeScript)
└── backend/     # FastAPI server, LangGraph workflow, SQLite database
```

---

## Setup

### Prerequisites

- Python 3.13
- Node 18+

---

### Backend

```bash
cd backend

# Create and activate a virtual environment
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create a .env file
cp .env.example .env           # or create manually
```

Edit `backend/.env` and add your Anthropic API key:

```
ANTHROPIC_API_KEY=sk-ant-...
```

Start the server:

```bash
uvicorn app.main:app --reload
```

The API runs at `http://localhost:8000`. Auto-generated docs are at `/docs`.

---

### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Create a .env file
echo "VITE_API_URL=http://localhost:8000" > .env
```

Start the dev server:

```bash
npm run dev
```

The app runs at `http://localhost:5173`.

> **Note:** The backend must be running before you open the frontend. The frontend makes API calls on load and the CORS config expects it at `localhost:5173`.

---

## How to Use

1. **Create a session** — On the home page, enter a company name, website URL, and your research objective (e.g. "book a discovery call to sell our analytics platform").

2. **Watch the workflow run** — The progress tracker shows each step in real time: Planner → Researcher → Analyzer → Quality Check → Report Generator. This takes 30–60 seconds.

3. **Read the report** — Once complete, the report appears with 9 sections: Company Overview, Products & Services, Target Customers, Business Signals, Risks & Challenges, Suggested Discovery Questions, Suggested Outreach Strategy, Unknowns, and Sources.

4. **Chat with the AI** — Use the chat panel below the report to ask follow-up questions. The AI answers using the report as context.

---

## More Details

- [architecture.md](architecture.md) — System diagram, LangGraph workflow walkthrough, database schema, and how the frontend tracks live progress.
