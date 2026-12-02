from fastapi import APIRouter

from src.routes.endpoints.chat import router as chat_router
from src.routes.endpoints.health import router as health_router
from src.routes.endpoints.rag import router as rag_router
from src.routes.endpoints.search import router as search_router

api_router = APIRouter()
api_router.include_router(health_router)
api_router.include_router(chat_router)
api_router.include_router(search_router)
api_router.include_router(rag_router)
