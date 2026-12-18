"""
Single entry point for every AI call in the app.

Providers (all have free tiers, see README):
  - gemini      Google AI Studio key (GEMINI_API_KEY)
  - groq        Groq key, no credit card (GROQ_API_KEY)
  - openrouter  OpenRouter key, free ":free" models (OPENROUTER_API_KEY)

How a call works:
  1. Providers are tried in LLM_PROVIDER_ORDER. Providers with no key are skipped.
  2. Each provider tries its models in order.
  3. Transient errors (overload, rate limit, timeout) are retried with backoff.
     Other errors (bad model name, bad key) skip straight to the next model.
  4. If everything fails, LLMUnavailable is raised and the API returns 503.
"""
import json
import logging
import re
import time
from typing import Callable

from config import settings

logger = logging.getLogger("cogniva.llm")

MAX_ATTEMPTS_PER_MODEL = 2
TRANSIENT_CODES = {429, 500, 502, 503, 504}
REQUEST_TIMEOUT_SECONDS = 60


class LLMUnavailable(Exception):
    """Raised when no provider and model could produce a response."""


# ---------- Provider clients (created only when a key is set) ----------

_gemini_client = None
_openai_clients: dict[str, object] = {}


def _get_gemini_client():
    global _gemini_client
    if _gemini_client is None:
        from google import genai
        from google.genai import types

        _gemini_client = genai.Client(
            api_key=settings.GEMINI_API_KEY,
            http_options=types.HttpOptions(timeout=REQUEST_TIMEOUT_SECONDS * 1000),
        )
    return _gemini_client


def _get_openai_compatible_client(name: str):
    """Groq and OpenRouter both speak the OpenAI API format."""
    if name not in _openai_clients:
        from openai import OpenAI

        if name == "groq":
            client = OpenAI(
                api_key=settings.GROQ_API_KEY,
                base_url="https://api.groq.com/openai/v1",
                timeout=REQUEST_TIMEOUT_SECONDS,
                max_retries=0,  # we handle retries ourselves
            )
        else:
            client = OpenAI(
                api_key=settings.OPENROUTER_API_KEY,
                base_url="https://openrouter.ai/api/v1",
                timeout=REQUEST_TIMEOUT_SECONDS,
                max_retries=0,
            )
        _openai_clients[name] = client
    return _openai_clients[name]


# ---------- One call per provider ----------

def _call_gemini(model: str, prompt: str, json_mode: bool, max_tokens: int, temperature: float) -> str:
    from google.genai import types

    response = _get_gemini_client().models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(
            temperature=temperature,
            max_output_tokens=max_tokens,
            response_mime_type="application/json" if json_mode else "text/plain",
        ),
    )
    return response.text or ""


def _call_openai_compatible(name: str):
    def call(model: str, prompt: str, json_mode: bool, max_tokens: int, temperature: float) -> str:
        # json_mode is handled by the prompt plus parse_json(), because not every
        # free model supports a strict JSON response setting.
        response = _get_openai_compatible_client(name).chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=max_tokens,
            temperature=temperature,
        )
        return response.choices[0].message.content or ""

    return call


def _providers() -> list[tuple[str, list[str], Callable]]:
    """Enabled providers in the configured order, each with its models and call function."""
    available = {
        "gemini": (bool(settings.GEMINI_API_KEY), settings.gemini_models_list, _call_gemini),
        "groq": (bool(settings.GROQ_API_KEY), settings.groq_models_list, _call_openai_compatible("groq")),
        "openrouter": (bool(settings.OPENROUTER_API_KEY), settings.openrouter_models_list,
                       _call_openai_compatible("openrouter")),
    }
    result = []
    for name in settings.provider_order_list:
        if name not in available:
            logger.warning("Unknown provider in LLM_PROVIDER_ORDER: %s", name)
            continue
        enabled, models, call = available[name]
        if enabled and models:
            result.append((name, models, call))
    return result


# ---------- Error handling ----------

def _status_code(exc: Exception):
    return getattr(exc, "code", None) or getattr(exc, "status_code", None)


def _is_transient(exc: Exception) -> bool:
    code = _status_code(exc)
    if code in TRANSIENT_CODES:
        return True
    if code is not None:
        return False  # other HTTP errors (400, 401, 404...) won't fix themselves
    name = type(exc).__name__.lower()
    return isinstance(exc, (TimeoutError, ConnectionError)) or "timeout" in name or "connection" in name


# ---------- Public API ----------

def generate_text(
    prompt: str,
    *,
    json_mode: bool = False,
    max_output_tokens: int = 2048,
    temperature: float = 0.3,
) -> str:
    last_error: Exception | None = None
    providers = _providers()

    if not providers:
        raise LLMUnavailable("No AI provider is configured. Add an API key to backend/.env.")

    for provider_name, models, call in providers:
        for model in models:
            for attempt in range(MAX_ATTEMPTS_PER_MODEL):
                try:
                    text = call(model, prompt, json_mode, max_output_tokens, temperature).strip()
                    if not text:
                        raise ValueError("Empty response from model")
                    logger.info("AI call succeeded via %s / %s", provider_name, model)
                    return text

                except Exception as exc:
                    last_error = exc
                    transient = _is_transient(exc)
                    logger.warning(
                        "%s / %s attempt %d/%d failed (transient=%s): %s",
                        provider_name, model, attempt + 1, MAX_ATTEMPTS_PER_MODEL, transient, exc,
                    )
                    if not transient:
                        break
                    if attempt < MAX_ATTEMPTS_PER_MODEL - 1:
                        time.sleep(2)

            logger.error("%s / %s exhausted, trying next", provider_name, model)
        logger.error("Provider %s exhausted, trying next provider", provider_name)

    logger.error("All AI providers failed. Last error: %s", last_error)
    raise LLMUnavailable(str(last_error))


def parse_json(text: str):
    """Strip accidental markdown fences, then parse. Raises json.JSONDecodeError on failure."""
    cleaned = re.sub(r"^\s*```(?:json)?\s*|\s*```\s*$", "", text.strip())
    return json.loads(cleaned)