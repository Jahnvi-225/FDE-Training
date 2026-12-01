from datetime import datetime, timezone
import logging
from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from src.schemas.error import ErrorResponse

logger = logging.getLogger("src")


class LLMServiceException(Exception):
    """Base exception for all LLM service-related errors."""

    def __init__(self, message: str, status_code: int = 500, error_type: str = "llm_error"):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.error_type = error_type


class LLMTimeoutException(LLMServiceException):
    """Raised when an LLM provider call exceeds the configured timeout."""

    def __init__(self, message: str = "Request to LLM provider timed out."):
        super().__init__(message, status_code=504, error_type="llm_timeout")


class AuthenticationException(LLMServiceException):
    """Raised when an API key is missing or rejected by the provider."""

    def __init__(self, message: str = "Missing or invalid API key."):
        super().__init__(message, status_code=401, error_type="authentication_error")


class UnsupportedModelException(LLMServiceException):
    """Raised when a requested model cannot be routed to any known provider."""

    def __init__(self, model: str):
        super().__init__(
            f"Unsupported or unrecognized model '{model}'. Supported providers: OpenAI, Anthropic, Groq.",
            status_code=400,
            error_type="unsupported_model",
        )


class ProviderAPIException(LLMServiceException):
    """Raised when a downstream LLM provider returns an API or rate-limit error."""

    def __init__(self, provider: str, message: str, status_code: int = 502):
        super().__init__(
            f"Provider '{provider}' error: {message}",
            status_code=status_code,
            error_type="provider_api_error",
        )


class DatabaseNotConfiguredException(LLMServiceException):
    """Raised when DATABASE_URL is missing."""

    def __init__(self, message: str = "DATABASE_URL is not configured."):
        super().__init__(message, status_code=503, error_type="database_not_configured")


class DocumentStoreException(LLMServiceException):
    """Raised when a Neon / pgvector database operation fails."""

    def __init__(self, message: str = "Document store operation failed."):
        super().__init__(message, status_code=502, error_type="document_store_error")


def register_exception_handlers(app: FastAPI) -> None:
    """Register global exception handlers on the FastAPI application."""

    @app.exception_handler(LLMServiceException)
    async def handle_llm_service_exception(request: Request, exc: LLMServiceException):
        logger.warning(
            f"Handled LLM exception on {request.url.path}: [{exc.error_type}] {exc.message}"
        )
        error_payload = ErrorResponse(
            error=exc.message,
            error_type=exc.error_type,
            status_code=exc.status_code,
            timestamp=datetime.now(timezone.utc),
        )
        return JSONResponse(
            status_code=exc.status_code,
            content=error_payload.model_dump(mode="json"),
        )

    @app.exception_handler(Exception)
    async def handle_unhandled_exception(request: Request, exc: Exception):
        logger.error(f"Unhandled exception on {request.url.path}: {str(exc)}", exc_info=True)
        error_payload = ErrorResponse(
            error="An unexpected internal server error occurred. Please check server logs.",
            error_type="internal_server_error",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            timestamp=datetime.now(timezone.utc),
        )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content=error_payload.model_dump(mode="json"),
        )
