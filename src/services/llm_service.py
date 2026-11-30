import asyncio
import json
import logging
import time
from typing import Any, AsyncGenerator, Optional, Tuple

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
from src.prompts import PROMPT_VERSIONS
from src.schemas.chat import ChatResponse, ChatToolResponse, TokenUsage
from src.data.books_tool import execute_tool

logger = logging.getLogger("src.llm")


class LLMService:
    """LLM service using Groq SDK with a fixed model and max_tokens."""

    @staticmethod
    def _build_messages(message: str, system_prompt: Optional[str] = None) -> list[dict[str, Any]]:
        messages: list[dict[str, Any]] = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": message})
        return messages

    @staticmethod
    def _get_groq_client() -> groq.AsyncGroq:
        if not GROQ_API_KEY:
            raise AuthenticationException(
                "Groq API key not configured. Set GROQ_API_KEY in your .env file."
            )
        return groq.AsyncGroq(api_key=GROQ_API_KEY, timeout=REQUEST_TIMEOUT_SECONDS)

    @classmethod
    async def generate(
        cls,
        message: str,
        system_prompt: Optional[str] = None,
    ) -> ChatResponse:
        """Call Groq SDK using the hardcoded model and max_tokens, enforcing timeouts and logging metrics."""
        provider = "Groq"
        selected_model = HARDCODED_MODEL
        resolved_system_prompt = PROMPT_VERSIONS.get(system_prompt) if system_prompt else None

        logger.info(
            f"[LLM Request Initiated] Provider: {provider} | Model: {selected_model} | "
            f"MaxTokens: {MAX_TOKENS} | PromptVersion: {system_prompt or 'none'}"
        )
        start_time = time.perf_counter()

        try:
            response_text, prompt_tokens, completion_tokens = await asyncio.wait_for(
                cls._call_groq(selected_model, message, resolved_system_prompt),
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

    @classmethod
    async def generate_with_tools(
        cls,
        message: str,
        tool_definitions: list[dict[str, Any]],
        system_prompt: Optional[str] = None,
    ) -> ChatToolResponse:
        """Call Groq SDK with tool-calling support, executing tools and returning the final response."""
        provider = "Groq"
        selected_model = HARDCODED_MODEL
        resolved_system_prompt = PROMPT_VERSIONS.get(system_prompt) if system_prompt else None

        logger.info(
            f"[LLM Tool Request Initiated] Provider: {provider} | Model: {selected_model} | "
            f"MaxTokens: {MAX_TOKENS} | PromptVersion: {system_prompt or 'none'}"
        )
        start_time = time.perf_counter()

        try:
            response_text, prompt_tokens, completion_tokens, tools_used = await asyncio.wait_for(
                cls._call_groq_with_tools(
                    selected_model, message, tool_definitions, resolved_system_prompt
                ),
                timeout=REQUEST_TIMEOUT_SECONDS,
            )
        except (asyncio.TimeoutError, TimeoutError):
            latency = round(time.perf_counter() - start_time, 3)
            logger.error(
                f"[LLM Tool Timeout] Provider: {provider} | Model: {selected_model} | "
                f"Latency: {latency:.3f}s ({latency * 1000:.1f}ms) | Timeout limit: {REQUEST_TIMEOUT_SECONDS}s"
            )
            raise LLMTimeoutException(
                f"Call to {provider} (model: '{selected_model}') exceeded timeout of {REQUEST_TIMEOUT_SECONDS}s."
            )
        except Exception as e:
            latency = round(time.perf_counter() - start_time, 3)
            logger.error(
                f"[LLM Tool Failure] Provider: {provider} | Model: {selected_model} | "
                f"Latency: {latency:.3f}s ({latency * 1000:.1f}ms) | Error: {str(e)}"
            )
            raise

        latency = round(time.perf_counter() - start_time, 3)
        total_tokens = prompt_tokens + completion_tokens

        logger.info(
            f"[LLM Tool Metrics] Provider: {provider} | Model: {selected_model} | "
            f"ToolsUsed: {tools_used} | Latency: {latency:.3f}s ({latency * 1000:.1f}ms) | "
            f"Tokens: [Prompt: {prompt_tokens}, Completion: {completion_tokens}, Total: {total_tokens}]"
        )

        return ChatToolResponse(
            response=response_text,
            model_used=selected_model,
            provider=provider,
            usage=TokenUsage(
                prompt_tokens=prompt_tokens,
                completion_tokens=completion_tokens,
                total_tokens=total_tokens,
            ),
            latency_seconds=latency,
            tools_used=tools_used,
        )

    @classmethod
    async def stream_generate(
        cls,
        message: str,
        system_prompt: Optional[str] = None,
    ) -> AsyncGenerator[str, None]:
        """Stream tokens live from Groq SDK as Server-Sent Events (SSE)."""
        provider = "Groq"
        selected_model = HARDCODED_MODEL
        resolved_system_prompt = PROMPT_VERSIONS.get(system_prompt) if system_prompt else None
        client = cls._get_groq_client()
        messages = cls._build_messages(message, resolved_system_prompt)

        logger.info(
            f"[LLM Stream Initiated] Provider: {provider} | Model: {selected_model} | "
            f"MaxTokens: {MAX_TOKENS} | PromptVersion: {system_prompt or 'none'}"
        )
        start_time = time.perf_counter()
        prompt_tokens = 0
        completion_tokens = 0

        try:
            async with asyncio.timeout(REQUEST_TIMEOUT_SECONDS):
                stream = await client.chat.completions.create(
                    model=selected_model,
                    messages=messages,
                    max_tokens=MAX_TOKENS,
                    stream=True,
                )
                async for chunk in stream:
                    if chunk.choices and chunk.choices[0].delta.content:
                        token = chunk.choices[0].delta.content
                        yield f"data: {json.dumps({'token': token})}\n\n"

                    usage = getattr(chunk, "usage", None) or getattr(
                        getattr(chunk, "x_groq", None), "usage", None
                    )
                    if usage:
                        prompt_tokens = getattr(usage, "prompt_tokens", 0) or 0
                        completion_tokens = getattr(usage, "completion_tokens", 0) or 0

            latency = round(time.perf_counter() - start_time, 3)
            total_tokens = prompt_tokens + completion_tokens
            logger.info(
                f"[LLM Stream Metrics] Provider: {provider} | Model: {selected_model} | "
                f"Latency: {latency:.3f}s ({latency * 1000:.1f}ms) | "
                f"Tokens: [Prompt: {prompt_tokens}, Completion: {completion_tokens}, Total: {total_tokens}]"
            )
            yield f"data: {json.dumps({'done': True, 'model_used': selected_model, 'latency_seconds': latency})}\n\n"

        except (asyncio.TimeoutError, TimeoutError):
            latency = round(time.perf_counter() - start_time, 3)
            logger.error(
                f"[LLM Stream Timeout] Provider: {provider} | Model: {selected_model} | "
                f"Latency: {latency:.3f}s ({latency * 1000:.1f}ms)"
            )
            yield f"data: {json.dumps({'error': 'Stream timed out', 'error_type': 'llm_timeout'})}\n\n"
        except groq.APIError as e:
            latency = round(time.perf_counter() - start_time, 3)
            logger.error(
                f"[LLM Stream Failure] Provider: {provider} | Model: {selected_model} | "
                f"Latency: {latency:.3f}s ({latency * 1000:.1f}ms) | Error: {e}"
            )
            yield f"data: {json.dumps({'error': str(e), 'error_type': 'provider_api_error'})}\n\n"

    @classmethod
    async def _call_groq(
        cls,
        model: str,
        message: str,
        system_prompt: Optional[str] = None,
    ) -> Tuple[str, int, int]:
        client = cls._get_groq_client()
        messages = cls._build_messages(message, system_prompt)

        try:
            response = await client.chat.completions.create(
                model=model,
                messages=messages,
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

    @classmethod
    async def _call_groq_with_tools(
        cls,
        model: str,
        message: str,
        tool_definitions: list[dict[str, Any]],
        system_prompt: Optional[str] = None,
    ) -> Tuple[str, int, int, list[str]]:
        client = cls._get_groq_client()
        messages = cls._build_messages(message, system_prompt)
        total_prompt_tokens = 0
        total_completion_tokens = 0
        tools_used: list[str] = []

        try:
            response = await client.chat.completions.create(
                model=model,
                messages=messages,
                tools=tool_definitions,
                tool_choice="auto",
                max_tokens=MAX_TOKENS,
            )
            if response.usage:
                total_prompt_tokens += response.usage.prompt_tokens
                total_completion_tokens += response.usage.completion_tokens

            assistant_message = response.choices[0].message

            if assistant_message.tool_calls:
                messages.append(
                    {
                        "role": "assistant",
                        "content": assistant_message.content or "",
                        "tool_calls": [
                            {
                                "id": tc.id,
                                "type": "function",
                                "function": {
                                    "name": tc.function.name,
                                    "arguments": tc.function.arguments,
                                },
                            }
                            for tc in assistant_message.tool_calls
                        ],
                    }
                )

                for tc in assistant_message.tool_calls:
                    tools_used.append(tc.function.name)
                    tool_result = execute_tool(tc.function.name, tc.function.arguments)
                    logger.info(
                        f"[Tool Executed] Name: {tc.function.name} | Args: {tc.function.arguments} | Result: {tool_result}"
                    )
                    messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": tc.id,
                            "name": tc.function.name,
                            "content": tool_result,
                        }
                    )

                final_response = await client.chat.completions.create(
                    model=model,
                    messages=messages,
                    max_tokens=MAX_TOKENS,
                )
                if final_response.usage:
                    total_prompt_tokens += final_response.usage.prompt_tokens
                    total_completion_tokens += final_response.usage.completion_tokens

                content = final_response.choices[0].message.content or ""
                return content, total_prompt_tokens, total_completion_tokens, tools_used

            content = assistant_message.content or ""
            return content, total_prompt_tokens, total_completion_tokens, tools_used

        except groq.AuthenticationError as e:
            raise AuthenticationException(f"Groq Authentication Failed: {e}")
        except groq.RateLimitError as e:
            raise ProviderAPIException("Groq", f"Rate limit reached: {e}", status_code=429)
        except groq.APITimeoutError as e:
            raise LLMTimeoutException(f"Groq timeout: {e}")
        except groq.APIError as e:
            raise ProviderAPIException("Groq", str(e), status_code=502)
