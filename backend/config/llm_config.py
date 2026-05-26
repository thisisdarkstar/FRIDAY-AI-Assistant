"""
LLM Configuration Module for FRIDAY AI

Supports multiple LLM providers with easy switching via environment variables.

Usage:
    Set LLM_PROVIDER in .env:
    - "local"      → Truly local (LM Studio, Ollama on localhost)
    - "cloud"      → Any cloud API (AgentRouter, OpenAI, Anthropic, Google, etc.)

Available Models:
    Local (LM Studio/Ollama): qwen2.5-1.5b-instruct, llama3, mistral, etc.
    Cloud (AgentRouter): glm-4, glm-4.5, glm-4.6, deepseek-v3.2, deepseek-r1-0528
    Cloud (OpenAI): gpt-4o, gpt-4o-mini, gpt-3.5-turbo
    Cloud (Anthropic): claude-3-5-sonnet-20241022
"""

import os
import logging
import threading
from typing import Optional, Dict, Any
from pathlib import Path
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

# Load .env file - check multiple locations
_project_root = Path(__file__).parent.parent.parent

# Priority: backend/.env (project specific), then root .env.
# .env.example is intentionally excluded — it contains placeholder values
# and must never be used as live config.
_env_paths = [
    _project_root / "backend" / ".env",
    _project_root / ".env",
]

for _env_path in _env_paths:
    if _env_path.exists():
        load_dotenv(_env_path, override=True)
        break


class LLMConfig:
    """
    Centralized LLM configuration.
    
    Environment Variables:
        LLM_PROVIDER         → local (LM Studio/Ollama) or cloud (API services)
        LLM_MODEL            → Model name
        LLM_API_KEY          → API key
        LLM_ENDPOINT         → Endpoint URL
        LLM_TEMPERATURE      → Temperature (default: 0.7)
        LLM_MAX_TOKENS       → Max tokens (default: 1500)
        LLM_TIMEOUT          → Timeout in seconds (default: 30)
        
    Examples:
        Local (LM Studio):   LLM_PROVIDER=local, LLM_ENDPOINT=http://localhost:1234/v1
        Cloud (AgentRouter): LLM_PROVIDER=cloud, LLM_ENDPOINT=https://agentrouter.org/v1
    """
    
    # Defaults
    DEFAULT_PROVIDER = "local"
    DEFAULT_LOCAL_ENDPOINT = "http://localhost:1234/v1"
    DEFAULT_LOCAL_API_KEY = "lm-studio"  # LM Studio accepts any non-empty string
    DEFAULT_CLOUD_ENDPOINT = "https://api.openai.com/v1"
    DEFAULT_MODEL_LOCAL = "qwen2.5-1.5b-instruct"
    DEFAULT_MODEL_CLOUD = "gpt-4o"
    
    # Temperature settings for different tasks
    TEMPERATURE_CREATIVE = 0.9
    TEMPERATURE_BALANCED = 0.7
    TEMPERATURE_PRECISE = 0.3
    
    def __init__(self):
        self._provider = os.getenv("LLM_PROVIDER", self.DEFAULT_PROVIDER).lower()
        self._model = os.getenv("LLM_MODEL", os.getenv("MODEL_NAME", ""))
        self._api_key = os.getenv("LLM_API_KEY", "")
        self._endpoint = os.getenv("LLM_ENDPOINT", os.getenv("OPENAI_API_BASE", ""))
        self._temperature = float(os.getenv("LLM_TEMPERATURE", "0.7"))
        self._max_tokens = int(os.getenv("LLM_MAX_TOKENS", "1500"))
        self._timeout = float(os.getenv("LLM_TIMEOUT", "30"))
        self._vision_model = os.getenv("VISION_MODEL", os.getenv("LLM_VISION_MODEL", ""))
        self._client_llm_enabled = self._env_bool("CLIENT_LLM_ENABLED", False)
        self._client_llm_provider = os.getenv("CLIENT_LLM_PROVIDER", "chrome-gemini-nano").lower()
        
        # Provider-specific API keys
        if not self._api_key:
            if self._provider == "openai":
                self._api_key = os.getenv("OPENAI_API_KEY", "")
            elif self._provider == "anthropic":
                self._api_key = os.getenv("ANTHROPIC_API_KEY", "")
            elif self._provider == "google":
                self._api_key = os.getenv("GOOGLE_API_KEY", "")
            elif self._provider == "ollama":
                self._api_key = "ollama"  # No key needed
        
        # Validate config
        self._validate()
    
    def _validate(self):
        """Validate configuration."""
        if not self._model:
            self._model = self._get_default_model()
        
        if not self._api_key and self._provider == "cloud":
            logger.warning(f"No API key set for cloud provider. Set LLM_API_KEY.")
        
        logger.info(f"LLM Config: provider={self._provider}, model={self._model}, endpoint={self._endpoint or 'default'}")

    @staticmethod
    def _env_bool(name: str, default: bool = False) -> bool:
        value = os.getenv(name)
        if value is None:
            return default
        return value.strip().lower() in {"1", "true", "yes", "on"}
    
    def _get_default_model(self) -> str:
        """Get default model for provider type."""
        if self._provider == "cloud":
            return self.DEFAULT_MODEL_CLOUD
        return self.DEFAULT_MODEL_LOCAL
    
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
        if self._provider == "local":
            return self.DEFAULT_LOCAL_ENDPOINT
        # For cloud, user must provide endpoint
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
    def vision_model(self) -> str:
        return self._vision_model

    @property
    def client_llm_enabled(self) -> bool:
        """Whether browser-side auxiliary LLM support is enabled."""
        return self._client_llm_enabled

    @property
    def client_llm_provider(self) -> str:
        """Browser/client-side auxiliary provider name."""
        return self._client_llm_provider

    @property
    def use_chrome_gemini_nano(self) -> bool:
        """True when Chrome Gemini Nano may be used for safe chat fallback."""
        return self._client_llm_enabled and self._client_llm_provider == "chrome-gemini-nano"

    @property
    def is_local(self) -> bool:
        """True if running truly local models (LM Studio, Ollama on localhost)."""
        return self._provider == "local"

    @property
    def is_cloud(self) -> bool:
        """True if using cloud API services (AgentRouter, OpenAI, Anthropic, etc.)."""
        return self._provider == "cloud"
    
    def get_openai_client_config(self) -> Dict[str, Any]:
        """Get config for OpenAI client."""
        config = {
            "api_key": self.api_key,
            "timeout": self.timeout,
            "max_retries": 2,
        }
        
        # Only add base_url for local/ollama
        if self.is_local:
            config["base_url"] = self.endpoint
        
        return config
    
    def get_smolagents_model_config(self) -> Dict[str, Any]:
        """Get config for smolagents LiteLLMModel."""
        config = {
            "model_id": self.model,
            "api_key": self.api_key,
        }
        
        # For local (LM Studio, Ollama), we need to specify the base_url
        # For cloud, AgentRouter and similar services handle it via endpoint
        if self.is_local or self.endpoint:
            config["api_base"] = self.endpoint
            
        return config
    
    def switch_provider(self, provider: str, model: Optional[str] = None):
        """Switch to a different provider at runtime."""
        old_provider = self._provider
        new_provider = provider.strip().lower()
        if not new_provider:
            raise ValueError("Provider name must not be empty")

        self._provider = new_provider

        if model:
            self._model = model
        elif self._model == self._get_default_model() or self._model == "":
            self._model = self._get_default_model()

        # Warn if switching to cloud without an API key configured
        if self._provider == "cloud" and not self._api_key:
            logger.warning(
                "Switched to cloud provider but LLM_API_KEY is not set; "
                "calls will likely fail"
            )

        logger.info(f"Switched LLM provider from {old_provider} to {self._provider}")

    def switch_client_llm(self, *, enabled: bool, provider: Optional[str] = None) -> None:
        """Switch optional browser/client-side LLM support at runtime."""
        old_enabled = self._client_llm_enabled
        old_provider = self._client_llm_provider
        self._client_llm_enabled = bool(enabled)
        if provider:
            self._client_llm_provider = provider.lower()
        logger.info(
            "Switched client LLM enabled=%s/%s provider=%s/%s",
            old_enabled,
            self._client_llm_enabled,
            old_provider,
            self._client_llm_provider,
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Export config as dict (without exposing API key)."""
        return {
            "provider": self._provider,
            "model": self._model,
            "endpoint": self.endpoint if self.is_local else "(cloud)",
            "temperature": self._temperature,
            "max_tokens": self._max_tokens,
            "timeout": self._timeout,
            "vision_model": self._vision_model,
            "client_llm_enabled": self._client_llm_enabled,
            "client_llm_provider": self._client_llm_provider,
            "is_local": self.is_local,
            "is_cloud": self.is_cloud,
            "use_chrome_gemini_nano": self.use_chrome_gemini_nano,
        }


# Singleton — guarded by a lock so concurrent first-calls don't each create
# their own instance (double-checked locking pattern).
_config: Optional[LLMConfig] = None
_config_lock = threading.Lock()


def get_llm_config() -> LLMConfig:
    """Get the LLM config singleton (thread-safe)."""
    global _config
    if _config is None:
        with _config_lock:
            if _config is None:
                _config = LLMConfig()
    return _config


def reload_llm_config(env_path: Optional[str | Path] = None) -> LLMConfig:
    """Reload environment values and rebuild the LLM config singleton."""
    global _config
    if env_path:
        load_dotenv(env_path, override=True)
    else:
        for _env_path in _env_paths:
            if _env_path.exists():
                load_dotenv(_env_path, override=True)
                break
    with _config_lock:
        _config = LLMConfig()
    return _config


# Convenience functions
def get_provider() -> str:
    """Get current provider."""
    return get_llm_config().provider

def get_model() -> str:
    """Get current model."""
    return get_llm_config().model

def is_local() -> bool:
    """Check if using local LLM."""
    return get_llm_config().is_local

def is_cloud() -> bool:
    """Check if using cloud LLM."""
    return get_llm_config().is_cloud

def switch_llm(provider: str, model: Optional[str] = None):
    """Switch LLM provider at runtime."""
    get_llm_config().switch_provider(provider, model)
