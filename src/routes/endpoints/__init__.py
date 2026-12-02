from src.routes.endpoints.chat import router as chat_router
from src.routes.endpoints.health import router as health_router
from src.routes.endpoints.rag import router as rag_router
from src.routes.endpoints.search import router as search_router

__all__ = ["chat_router", "health_router", "search_router", "rag_router"]
