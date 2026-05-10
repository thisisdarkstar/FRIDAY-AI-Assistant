"""
Coding-specific LLM configuration for FRIDAY's hybrid coding tool.

Reads CODING_* env vars - independent from the main LLM_* config so you can
run a fast model for intent/chat and a code-capable model for generation.

Falls back to LLM_* values when CODING_* vars are not set.

Supported providers:
  local            - LM Studio or Ollama via OpenAI-compatible endpoint
  openai           - OpenAI API (gpt-4o, gpt-4o-mini, etc.)
  gemini           - Google Gemini via its OpenAI-compatible endpoint
  openai_compatible - Any custom OpenAI-compatible API
"""

from __future__ import annotations

import logging
import os
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

logger = logging.getLogger(__name__)

# Reuse the same .env the rest of the project uses
_project_root = Path(__file__).parent.parent.parent
for _p in [_project_root / "backend" / ".env", _project_root / ".env"]:
    if _p.exists():
        load_dotenv(_p, override=False)  # don't override already-loaded vars
        break

# Gemini's OpenAI-compatible base URL
_GEMINI_ENDPOINT = "https://generativelanguage.googleapis.com/v1beta/openai/"

# LiteLLM model-ID prefixes used by smolagents
_LITELLM_PREFIX = {
    "openai": "openai/",
    "gemini": "gemini/",
    "local": "openai/",         # LiteLLM treats local endpoints as openai-compatible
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
        ).lower()

        self._model = (
            os.getenv("CODING_MODEL")
            or os.getenv("LLM_MODEL", "")
        )

        # Optional: separate lighter model just for plan mode
        self._plan_model = os.getenv("CODING_PLAN_MODEL") or ""

        self._api_key = (
            os.getenv("CODING_API_KEY")
            or os.getenv("LLM_API_KEY")
            or self._provider_default_key()
        )

        # Only inherit LLM_ENDPOINT for local/compatible providers.
        # Gemini and OpenAI have well-known endpoints; don't let a local
        # LM Studio endpoint accidentally override them.
        explicit_endpoint = os.getenv("CODING_ENDPOINT", "")
        if explicit_endpoint:
            self._endpoint = explicit_endpoint
        elif self._provider in ("local", "openai_compatible"):
            self._endpoint = os.getenv("LLM_ENDPOINT", "")
        else:
            self._endpoint = ""

        self._temperature = float(
            os.getenv("CODING_TEMPERATURE", os.getenv("LLM_TEMPERATURE", "0.2"))
        )
        self._max_tokens = int(
            os.getenv("CODING_MAX_TOKENS", "4096")
        )
        self._timeout = float(
            os.getenv("CODING_TIMEOUT", os.getenv("LLM_TIMEOUT", "120"))
        )
        self._max_fix_attempts = int(os.getenv("CODING_MAX_FIX_ATTEMPTS", "3"))

        if not self._model:
            self._model = self._default_model()

        logger.info(
            "CodingConfig: provider=%s model=%s plan_model=%s",
            self._provider, self._model, self._plan_model or "(same as model)",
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
    def plan_model(self) -> str:
        return self._plan_model or self._model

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
        return ""  # OpenAI - library uses its default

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
        return self._provider in ("local", "openai_compatible")

    # ------------------------------------------------------------------
    # Client configs
    # ------------------------------------------------------------------

    def get_openai_client_config(self) -> dict[str, Any]:
        """Config dict for constructing an `openai.OpenAI` client."""
        cfg: dict[str, Any] = {
            "api_key": self.api_key or "no-key",
            "timeout": self.timeout,
            "max_retries": 2,
        }
        if self.endpoint:
            cfg["base_url"] = self.endpoint
        return cfg

    def get_smolagents_model_config(self, model_override: str = "") -> dict[str, Any]:
        """
        Config dict for `smolagents.LiteLLMModel`.

        LiteLLM needs a prefixed model ID like `openai/gpt-4o` or
        `gemini/gemini-2.0-flash`. We add the prefix automatically.
        """
        model = model_override or self._model
        prefix = _LITELLM_PREFIX.get(self._provider, "openai/")

        # Only prepend prefix if not already there
        if not any(model.startswith(p.rstrip("/")) for p in _LITELLM_PREFIX.values()):
            model_id = f"{prefix}{model}"
        else:
            model_id = model

        cfg: dict[str, Any] = {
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
            "local": self._DEFAULT_LOCAL_KEY,
            "openai_compatible": "no-key",
        }
        return keys.get(self._provider, "")

    def _default_model(self) -> str:
        if self._provider in ("local", "openai_compatible"):
            return self._DEFAULT_LOCAL_MODEL
        if self._provider == "gemini":
            return "gemini-2.0-flash"
        return self._DEFAULT_CLOUD_MODEL


_config: CodingConfig | None = None


def get_coding_config() -> CodingConfig:
    global _config
    if _config is None:
        _config = CodingConfig()
    return _config


def reload_coding_config(env_path: str | Path | None = None) -> CodingConfig:
    """Reload environment values and rebuild the coding config singleton."""
    global _config
    if env_path:
        load_dotenv(env_path, override=True)
    else:
        for _p in [_project_root / "backend" / ".env", _project_root / ".env"]:
            if _p.exists():
                load_dotenv(_p, override=True)
                break
    _config = CodingConfig()
    return _config
