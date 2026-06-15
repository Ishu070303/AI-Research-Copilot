"""FastAPI application entrypoint."""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.core.logging import setup_logging
from app.core.exceptions import register_exception_handlers
from app.db.database import init_db
from app.api.routes import sessions, workflow, chat

setup_logging()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize DB on startup, clean up on shutdown."""
    init_db()
    yield


app = FastAPI(
    title="AI Research Copilot",
    description="LangGraph-powered company research assistant for sales preparation.",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS — allow Vite dev server and any additional origins from config
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

register_exception_handlers(app)

# Register routers
app.include_router(sessions.router)
app.include_router(workflow.router)
app.include_router(chat.router)


@app.get("/health")
def health_check() -> dict:
    """Simple liveness probe."""
    return {"status": "ok", "service": "ai-research-copilot"}
