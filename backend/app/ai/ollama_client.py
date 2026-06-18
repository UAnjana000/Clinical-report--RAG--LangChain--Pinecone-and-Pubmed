"""Ollama client wrapper: chat (llama3.1:8b) and embeddings (nomic-embed-text).

All LLM and embedding traffic goes through OLLAMA_BASE_URL. No external paid APIs.
"""

import json
import logging
import time
from typing import Any, TypeVar

import httpx
from pydantic import BaseModel, ValidationError

from app.ai.errors import OllamaResponseError, OllamaUnreachableError
from app.config import get_settings

logger = logging.getLogger(__name__)

_TRANSIENT_RETRY_DELAY = 1.0

T = TypeVar("T", bound=BaseModel)


class OllamaClient:
    def __init__(self) -> None:
        settings = get_settings()
        self._base_url = settings.OLLAMA_BASE_URL.rstrip("/")
        self._chat_model = settings.OLLAMA_CHAT_MODEL
        self._embed_model = settings.OLLAMA_EMBED_MODEL
        self._timeout = settings.OLLAMA_TIMEOUT

    def _post(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        """POST with one retry on transient transport/5xx failure."""
        url = f"{self._base_url}{path}"
        last_exc: Exception | None = None
        for attempt in range(2):
            try:
                with httpx.Client(timeout=self._timeout) as client:
                    response = client.post(url, json=payload)
                if response.status_code >= 500:
                    raise OllamaUnreachableError(
                        f"Ollama returned {response.status_code} for {path}"
                    )
                response.raise_for_status()
                return response.json()
            except (httpx.TransportError, OllamaUnreachableError) as exc:
                last_exc = exc
                if attempt == 0:
                    logger.warning("Ollama transient failure on %s, retrying: %s", path, exc)
                    time.sleep(_TRANSIENT_RETRY_DELAY)
                    continue
            except httpx.HTTPStatusError as exc:
                raise OllamaResponseError(f"Ollama error on {path}: {exc}") from exc
        raise OllamaUnreachableError(
            f"Ollama unreachable at {self._base_url} after retry"
        ) from last_exc

    def chat(self, prompt: str, *, system: str | None = None, temperature: float = 0.1,
             json_format: bool = False) -> str:
        """Single-turn chat completion. Returns the assistant message content."""
        messages: list[dict[str, str]] = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})

        payload: dict[str, Any] = {
            "model": self._chat_model,
            "messages": messages,
            "stream": False,
            "options": {"temperature": temperature},
        }
        if json_format:
            payload["format"] = "json"

        data = self._post("/api/chat", payload)
        try:
            return data["message"]["content"]
        except (KeyError, TypeError) as exc:
            raise OllamaResponseError(f"Unexpected chat response shape: {data}") from exc

    def chat_json(self, prompt: str, schema: type[T], *, system: str | None = None,
                  temperature: float = 0.1) -> T:
        """Chat constrained to JSON, validated against a pydantic schema.

        llama3.1:8b is weak at structured output, so we force JSON format and
        validate-and-retry once before giving up.
        """
        last_exc: Exception | None = None
        for attempt in range(2):
            raw = self.chat(prompt, system=system, temperature=temperature, json_format=True)
            try:
                return schema.model_validate_json(raw)
            except ValidationError as exc:
                last_exc = exc
                logger.warning("JSON validation failed (attempt %d): %s", attempt + 1, exc)
                try:
                    return schema.model_validate(json.loads(raw))
                except (ValidationError, json.JSONDecodeError):
                    continue
        raise OllamaResponseError(
            f"Could not get valid JSON for {schema.__name__} after retry"
        ) from last_exc

    def embed(self, text: str) -> list[float]:
        """Embed a single text into a 768-dim vector."""
        data = self._post("/api/embeddings", {"model": self._embed_model, "prompt": text})
        embedding = data.get("embedding")
        if not embedding:
            raise OllamaResponseError(f"Empty embedding for input (len={len(text)})")
        return embedding

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        return [self.embed(text) for text in texts]


_client: OllamaClient | None = None


def get_ollama_client() -> OllamaClient:
    global _client
    if _client is None:
        _client = OllamaClient()
    return _client
