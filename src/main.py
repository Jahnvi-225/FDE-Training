import asyncio
import sys
from fastapi import FastAPI
import uvicorn

import helpers.date_helper
import helpers.file_helper
import helpers.string_helper
import helpers.validation_helper

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

from src.core.exceptions import register_exception_handlers
from src.core.logging import setup_logging
from src.routes.index import api_router

setup_logging()

app = FastAPI(
    title="FDE Training Multi-Provider LLM API",
    version="0.1.0",
    description="FastAPI service integrating OpenAI, Anthropic, and Groq with timeouts and global error handling.",
)

register_exception_handlers(app)
app.include_router(api_router)


def start():
    uvicorn.run("src.main:app", host="127.0.0.1", port=8000, reload=True)


if __name__ == "__main__":
    start()
