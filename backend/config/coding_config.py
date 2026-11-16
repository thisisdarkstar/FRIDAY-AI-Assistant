"""
Coding-specific LLM configuration for FRIDAY's hybrid coding agent.

Reads CODING_* env vars — independent from the main LLM_* config so you can
run a fast model for intent/chat and a code-capable model for generation.

Falls back to LLM_* values when CODING_* vars are not set.

Supported providers:
  local            — LM Studio or Ollama via OpenAI-compatible endpoint
  ollama           — Ollama local endpoint
  openai           — OpenAI API (gpt-4o, gpt-4o-mini, etc.)
  gemini           — Google Gemini via its OpenAI-compatible endpoint
  groq             — Groq API
  openrouter       — OpenRouter API
  openai_compatible — Any custom OpenAI-compatible API
"""

from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Any, Dict, Optional

from dotenv import load_dotenv

logger = logging.getLogger(__name__)

# Reuse the same .env the rest of the project uses
_project_root = Path(__file__).resolve().parent.parent.parent
for _p in [_project_root / "backend" / ".env", _project_root / ".env"]:
    if _p.exists():
        load_dotenv(_p, override=False)
        break

# Gemini's OpenAI-compatible base URL
_GEMINI_ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/openai/"

# LiteLLM model-ID prefixes used by smolagents
_LITELLM_PREFIX = {
    "openai": "openai/",
    "gemini": "gemini/",
    "local": "openai/",
    "ollama": "openai/",
    "groq": "groq/",
    "openrouter": "openrouter/",
    "openai_compatible": "openai/",
}


class CodingConfig:
    """
    Configuration for the CodingAgent's LLM backend.

    Priority for each setting:
      1. CODING_* env var (explicit coding override)
      2. LLM_* env var (project-wide fallback)
      3. Hard-coded default
    """

    _DEFAULT_LOCAL_ENDPOINT = "http://localhost:1234/v1"
    _DEFAULT_LOCAL_KEY = "sk-lm-y2l9IcPo:NmW1w9fgZWU06B4tZppU"
    _DEFAULT_LOCAL_MODEL = "qwen3.5-9b-sushi-coder-rl"
    _DEFAULT_CLOUD_MODEL = "gpt-4o"

    def __init__(self) -> None:
        self._provider = (
            os.getenv("CODING_PROVIDER")
            or os.getenv("LLM_PROVIDER", "local")
        ).lower().strip()

        self._model = (
            os.getenv("CODING_MODEL")
            or os.getenv("LLM_MODEL", "")
        ).strip()

        self._api_key = (
            os.getenv("CODING_API_KEY")
            or os.getenv("LLM_API_KEY")
            or self._provider_default_key()
        ).strip()

        # Endpoint resolution
        explicit_endpoint = os.getenv("CODING_ENDPOINT", "").strip()
        if explicit_endpoint:
            self._endpoint = explicit_endpoint
        elif self._provider == "gemini":
            self._endpoint = _GEMINI_ENDPOINT
        elif self._provider == "groq":
            self._endpoint = "https://api.groq.com/openai/v1"
        elif self._provider == "openrouter":
            self._endpoint = "https://openrouter.ai/api/v1"
        elif self._provider == "ollama":
            self._endpoint = os.getenv("LLM_ENDPOINT", "http://localhost:11434/v1")
        elif self._provider in ("local", "openai_compatible"):
            self._endpoint = os.getenv("LLM_ENDPOINT", self._DEFAULT_LOCAL_ENDPOINT)
        else:
            self._endpoint = ""

        try:
            self._temperature = float(
                os.getenv("CODING_TEMPERATURE", os.getenv("LLM_TEMPERATURE", "0.2"))
            )
        except ValueError:
            self._temperature = 0.2

        try:
            self._max_tokens = int(
                os.getenv("CODING_MAX_TOKENS", "4096")
            )
        except ValueError:
            self._max_tokens = 4096

        try:
            self._timeout = float(
                os.getenv("CODING_TIMEOUT", os.getenv("LLM_TIMEOUT", "120"))
            )
        except ValueError:
            self._timeout = 120.0

        try:
            self._max_fix_attempts = int(os.getenv("CODING_MAX_FIX_ATTEMPTS", "3"))
        except ValueError:
            self._max_fix_attempts = 3

        if not self._model:
            self._model = self._default_model()

        logger.info(
            "CodingConfig initialized: provider=%s model=%s endpoint=%s",
            self._provider, self._model, self._endpoint,
        )

    # ------------------------------------------------------------------
    # Properties
    # ------------------------------------------------------------------

    @property
    def provider(self) -> str:
        return self._provider

    @property
    def model(self) -> str:
        return self._model

    @property
    def api_key(self) -> str:
        return self._api_key

    @property
    def endpoint(self) -> str:
        if self._endpoint:
            return self._endpoint
        if self._provider == "gemini":
            return _GEMINI_ENDPOINT
        if self._provider in ("local", "openai_compatible"):
            return self._DEFAULT_LOCAL_ENDPOINT
        return ""

    @property
    def temperature(self) -> float:
        return self._temperature

    @property
    def max_tokens(self) -> int:
        return self._max_tokens

    @property
    def timeout(self) -> float:
        return self._timeout

    @property
    def max_fix_attempts(self) -> int:
        return self._max_fix_attempts

    @property
    def is_local(self) -> bool:
        return self._provider in ("local", "ollama", "openai_compatible")

    # ------------------------------------------------------------------
    # Client configs
    # ------------------------------------------------------------------

    def get_openai_client_config(self) -> Dict[str, Any]:
        """Config dict for constructing an `openai.OpenAI` client."""
        cfg: Dict[str, Any] = {
            "api_key": self.api_key or "no-key",
            "timeout": self.timeout,
            "max_retries": 2,
        }
        if self.endpoint:
            cfg["base_url"] = self.endpoint
        return cfg

    def get_smolagents_model_config(self, model_override: str = "") -> Dict[str, Any]:
        """
        Config dict for `smolagents.LiteLLMModel`.
        LiteLLM needs a prefixed model ID like `openai/gpt-4o` or `gemini/gemini-2.0-flash`.
        """
        model = model_override or self._model
        prefix = _LITELLM_PREFIX.get(self._provider, "openai/")

        if not any(model.startswith(p.rstrip("/")) for p in _LITELLM_PREFIX.values()):
            model_id = f"{prefix}{model}"
        else:
            model_id = model

        cfg: Dict[str, Any] = {
            "model_id": model_id,
            "api_key": self.api_key or "no-key",
        }
        if self.endpoint:
            cfg["api_base"] = self.endpoint

        return cfg

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _provider_default_key(self) -> str:
        keys = {
            "openai": os.getenv("OPENAI_API_KEY", ""),
            "gemini": os.getenv("GOOGLE_API_KEY", ""),
            "groq": os.getenv("GROQ_API_KEY", ""),
            "openrouter": os.getenv("OPENROUTER_API_KEY", ""),
            "ollama": "ollama",
            "local": self._DEFAULT_LOCAL_KEY,
            "openai_compatible": "no-key",
        }
        return keys.get(self._provider, "")

    def _default_model(self) -> str:
        if self._provider in ("local", "openai_compatible"):
            return self._DEFAULT_LOCAL_MODEL
        if self._provider == "ollama":
            return "friday:latest"
        if self._provider == "gemini":
            return "gemini-2.0-flash"
        if self._provider == "groq":
            return "llama-3.3-70b-versatile"
        if self._provider == "openrouter":
            return "liquid/lfm-2.5-2.6b:free"
        return self._DEFAULT_CLOUD_MODEL


_config: Optional[CodingConfig] = None


def get_coding_config() -> CodingConfig:
    global _config
    if _config is None:
        _config = CodingConfig()
    return _config
