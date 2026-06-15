"""Custom exception classes and FastAPI exception handlers."""
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse


class SessionNotFound(Exception):
    """Raised when a session ID does not exist in the database."""

    def __init__(self, session_id: str) -> None:
        self.session_id = session_id
        super().__init__(f"Session '{session_id}' not found")


class WorkflowExecutionError(Exception):
    """Raised when the LangGraph workflow encounters an unrecoverable error."""

    def __init__(self, message: str, session_id: str | None = None) -> None:
        self.session_id = session_id
        super().__init__(message)


class LLMError(Exception):
    """Raised when an Anthropic API call fails."""

    def __init__(self, message: str, original: Exception | None = None) -> None:
        self.original = original
        super().__init__(message)


def register_exception_handlers(app: FastAPI) -> None:
    """Attach global handlers so all errors return consistent JSON."""

    @app.exception_handler(SessionNotFound)
    async def session_not_found_handler(request: Request, exc: SessionNotFound) -> JSONResponse:
        return JSONResponse(
            status_code=404,
            content={"error": "session_not_found", "detail": str(exc)},
        )

    @app.exception_handler(WorkflowExecutionError)
    async def workflow_error_handler(request: Request, exc: WorkflowExecutionError) -> JSONResponse:
        return JSONResponse(
            status_code=500,
            content={"error": "workflow_execution_error", "detail": str(exc)},
        )

    @app.exception_handler(LLMError)
    async def llm_error_handler(request: Request, exc: LLMError) -> JSONResponse:
        return JSONResponse(
            status_code=502,
            content={"error": "llm_error", "detail": str(exc)},
        )

    @app.exception_handler(Exception)
    async def generic_handler(request: Request, exc: Exception) -> JSONResponse:
        return JSONResponse(
            status_code=500,
            content={"error": "internal_server_error", "detail": str(exc)},
        )
