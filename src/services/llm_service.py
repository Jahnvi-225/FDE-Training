import asyncio
import logging
import time
from typing import Tuple

import groq

from src.core.config import (
    GROQ_API_KEY,
    HARDCODED_MODEL,
    MAX_TOKENS,
    REQUEST_TIMEOUT_SECONDS,
)
from src.core.exceptions import (
    AuthenticationException,
    LLMTimeoutException,
    ProviderAPIException,
)
from src.schemas.chat import ChatResponse, TokenUsage

logger = logging.getLogger("src.llm")


class LLMService:
    """LLM service using Groq SDK with a fixed model and max_tokens."""

    @classmethod
    async def generate(cls, message: str) -> ChatResponse:
        """Call Groq SDK using the hardcoded model and max_tokens, enforcing timeouts and logging metrics."""
        provider = "Groq"
        selected_model = HARDCODED_MODEL

        logger.info(
            f"[LLM Request Initiated] Provider: {provider} | Model: {selected_model} | MaxTokens: {MAX_TOKENS}"
        )
        start_time = time.perf_counter()

        try:
            response_text, prompt_tokens, completion_tokens = await asyncio.wait_for(
                cls._call_groq(selected_model, message),
                timeout=REQUEST_TIMEOUT_SECONDS,
            )
        except (asyncio.TimeoutError, TimeoutError):
            latency = round(time.perf_counter() - start_time, 3)
            logger.error(
                f"[LLM Timeout] Provider: {provider} | Model: {selected_model} | "
                f"Latency: {latency:.3f}s ({latency * 1000:.1f}ms) | Timeout limit: {REQUEST_TIMEOUT_SECONDS}s"
            )
            raise LLMTimeoutException(
                f"Call to {provider} (model: '{selected_model}') exceeded timeout of {REQUEST_TIMEOUT_SECONDS}s."
            )
        except Exception as e:
            latency = round(time.perf_counter() - start_time, 3)
            logger.error(
                f"[LLM Failure] Provider: {provider} | Model: {selected_model} | "
                f"Latency: {latency:.3f}s ({latency * 1000:.1f}ms) | Error: {str(e)}"
            )
            raise

        latency = round(time.perf_counter() - start_time, 3)
        total_tokens = prompt_tokens + completion_tokens

        logger.info(
            f"[LLM Metrics] Provider: {provider} | Model: {selected_model} | "
            f"Latency: {latency:.3f}s ({latency * 1000:.1f}ms) | "
            f"Tokens: [Prompt: {prompt_tokens}, Completion: {completion_tokens}, Total: {total_tokens}]"
        )

        return ChatResponse(
            response=response_text,
            model_used=selected_model,
            provider=provider,
            usage=TokenUsage(
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                total_tokens=total_tokens,
            ),
            latency_seconds=latency,
        )

    @staticmethod
    async def _call_groq(model: str, message: str) -> Tuple[str, int, int]:
        if not GROQ_API_KEY:
            raise AuthenticationException(
                "Groq API key not configured. Set GROQ_API_KEY in your .env file."
            )

        client = groq.AsyncGroq(api_key=GROQ_API_KEY, timeout=REQUEST_TIMEOUT_SECONDS)

        try:
            response = await client.chat.completions.create(
                model=model,
                messages=[{"role": "user", "content": message}],
                max_tokens=MAX_TOKENS,
            )
            content = response.choices[0].message.content or ""
            prompt_tokens = response.usage.prompt_tokens if response.usage else 0
            completion_tokens = response.usage.completion_tokens if response.usage else 0
            return content, prompt_tokens, completion_tokens

        except groq.AuthenticationError as e:
            raise AuthenticationException(f"Groq Authentication Failed: {e}")
        except groq.RateLimitError as e:
            raise ProviderAPIException("Groq", f"Rate limit reached: {e}", status_code=429)
        except groq.APITimeoutError as e:
            raise LLMTimeoutException(f"Groq timeout: {e}")
        except groq.APIError as e:
            raise ProviderAPIException("Groq", str(e), status_code=502)
