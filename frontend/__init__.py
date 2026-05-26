"""
FRIDAY Web Dashboard - Flask Server
Provides REST API for system controls and serves the web dashboard
"""

import os
import threading
import logging
import hmac
import secrets
import time
from datetime import datetime, timezone
from pathlib import Path
from flask import Flask, render_template, jsonify, request, g
from flask_cors import CORS

from backend.utils.friday_logging import (
    configure_logging,
    get_request_id,
    new_request_id,
    reset_request_id,
    set_request_id,
)
configure_logging(log_file="friday.log")
logger = logging.getLogger(__name__)


def _agent_response_payload(agent, query: str, envelope: dict) -> dict:
    payload = {
        'success': True,
        'query': query,
        'response': envelope.get('text', ''),
        'text': envelope.get('text', ''),
        'display': envelope.get('display', envelope.get('text', '')),
        'speech': envelope.get('speech', envelope.get('text', '')),
        'intent': envelope.get('intent'),
        'status': envelope.get('status', 'completed'),
        'source': envelope.get('source'),
        'request_id': envelope.get('request_id') or get_request_id(),
        'pending': envelope.get('pending'),
        'requires_reply': envelope.get('requires_reply', False),
        'interaction_type': envelope.get('interaction_type'),
        'choices': envelope.get('choices') or [],
        'artifacts': envelope.get('artifacts') or [],
        'timing': envelope.get('timing') or {},
        'client_llm': envelope.get('client_llm'),
    }
    return payload


def _ensure_text_agent():
    from backend.agent.friday_agent import FridayAgent

    if not hasattr(app, '_friday_agent') or app._friday_agent is None:
        app._friday_agent = FridayAgent()
    return app._friday_agent


def _current_session_agent():
    text_agent = getattr(app, '_friday_agent', None)
    for agent in (globals().get('_voice_agent'), text_agent):
        if agent is not None and getattr(agent, 'has_pending_interaction', lambda: False)():
            return agent
    if globals().get('_voice_agent') is not None:
        return globals()['_voice_agent']
    return _ensure_text_agent()


def _agent_for_command():
    for agent in (globals().get('_voice_agent'), getattr(app, '_friday_agent', None)):
        if agent is not None and getattr(agent, 'has_pending_interaction', lambda: False)():
            return agent
    return _ensure_text_agent()


def _dispatch_tool_for_api(action_line: str, **kwargs) -> dict:
    """Run a tool through the dispatcher and return a JSON-ready payload."""
    agent = _ensure_text_agent()
    result = agent.dispatcher.dispatch_result(action_line, **kwargs)
    if result is None:
        return {'success': False, 'error': 'Tool not found'}

    payload = dict(result.data) if isinstance(result.data, dict) else {}
    payload.setdefault('success', result.success)
    if result.output:
        payload.setdefault('message', result.output)
        payload.setdefault('response', result.output)
    if result.error:
        payload.setdefault('error', result.error)
    if result.needs_confirmation:
        payload['requires_confirmation'] = True
    sync = getattr(agent, "_sync_agent_state_from_memory", None)
    if callable(sync):
        sync()
    return payload


def _settings_env_path() -> str:
    configured = os.getenv("FRIDAY_ENV_PATH")
    if configured:
        return configured
    return str(Path(__file__).resolve().parent.parent / ".env")


def _dashboard_cors_origins() -> list[str]:
    configured = os.getenv("FRIDAY_CORS_ORIGINS", "")
    origins = {
        "http://localhost:9999",
        "http://127.0.0.1:9999",
    }
    for item in configured.split(","):
        origin = item.strip().rstrip("/")
        if origin:
            origins.add(origin)
    return sorted(origins)


def dashboard_bind_host() -> str:
    """Host used by the local dashboard server. Defaults to localhost-only."""
    return (os.getenv("FRIDAY_DASHBOARD_HOST", "127.0.0.1").strip() or "127.0.0.1")


def dashboard_bind_port() -> int:
    try:
        return int(os.getenv("FRIDAY_DASHBOARD_PORT", "9999"))
    except (TypeError, ValueError):
        return 9999


def dashboard_url(host: str | None = None, port: int | None = None) -> str:
    bind_host = host or dashboard_bind_host()
    display_host = "localhost" if bind_host in {"0.0.0.0", "127.0.0.1", "::"} else bind_host
    return f"http://{display_host}:{port or dashboard_bind_port()}"


_ALLOWED_CORS_ORIGINS = _dashboard_cors_origins()
_WRITE_METHODS = {"POST", "PUT", "PATCH", "DELETE"}
_WRITE_TOKEN_HEADER = "X-Friday-Write-Token"
_WRITE_TOKEN = os.getenv("FRIDAY_WRITE_TOKEN") or secrets.token_urlsafe(32)

# Create Flask app
app = Flask(__name__,
    template_folder='templates',
    static_folder='static'
)
app.config['SECRET_KEY'] = os.getenv("FRIDAY_SECRET_KEY") or secrets.token_hex(32)
app.config['FRIDAY_WRITE_TOKEN'] = _WRITE_TOKEN

# Enable CORS only for the local dashboard/API surface.
CORS(app, resources={r"/api/*": {"origins": _ALLOWED_CORS_ORIGINS}})

_LOW_NOISE_ENDPOINTS = {
    "/api/system",
    "/api/tts/status",
    "/api/voice/status",
    "/api/client-log",
}


@app.before_request
def _start_request_log():
    request_id = request.headers.get("X-Request-ID") or new_request_id("http")
    g._request_id_token = set_request_id(request_id)
    g._request_started_at = time.perf_counter()
    g._request_log_level = logging.DEBUG if request.path in _LOW_NOISE_ENDPOINTS else logging.INFO
    logger.log(
        g._request_log_level,
        "HTTP start method=%s path=%s remote=%s",
        request.method,
        request.path,
        request.remote_addr,
    )
    origin = (request.headers.get("Origin") or "").rstrip("/")
    if request.method in _WRITE_METHODS and origin and origin not in _ALLOWED_CORS_ORIGINS:
        logger.warning("Blocked cross-origin write request origin=%s path=%s", origin, request.path)
        return jsonify({
            'success': False,
            'error': 'Cross-origin write request blocked',
        }), 403
    if request.method in _WRITE_METHODS and request.path.startswith("/api/"):
        provided_token = request.headers.get(_WRITE_TOKEN_HEADER, "")
        if not provided_token or not hmac.compare_digest(provided_token, _WRITE_TOKEN):
            logger.warning("Blocked API write with missing or invalid dashboard token path=%s", request.path)
            return jsonify({
                'success': False,
                'error': 'Dashboard write token required',
            }), 403


@app.after_request
def _finish_request_log(response):
    started_at = getattr(g, "_request_started_at", None)
    duration_ms = (time.perf_counter() - started_at) * 1000 if started_at else 0.0
    level = getattr(g, "_request_log_level", logging.INFO)
    if response.status_code >= 500:
        level = logging.ERROR
    elif response.status_code >= 400:
        level = logging.WARNING

    response.headers["X-Request-ID"] = get_request_id()
    logger.log(
        level,
        "HTTP end method=%s path=%s status=%s duration_ms=%.1f",
        request.method,
        request.path,
        response.status_code,
        duration_ms,
    )
    return response


@app.teardown_request
def _clear_request_log_context(exc):
    if exc is not None:
        logger.error(
            "HTTP unhandled exception method=%s path=%s",
            request.method,
            request.path,
            exc_info=(type(exc), exc, exc.__traceback__),
        )
    reset_request_id(getattr(g, "_request_id_token", None))

# ---------------------------------------------------------------------------
# HTML Template Route
# ---------------------------------------------------------------------------

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html', write_token=_WRITE_TOKEN)


# ---------------------------------------------------------------------------
# Browser Client Diagnostics
# ---------------------------------------------------------------------------

from frontend.routes.client import create_client_blueprint

app.register_blueprint(create_client_blueprint())

from frontend.routes.client_llm import create_client_llm_blueprint

app.register_blueprint(create_client_llm_blueprint(
    lambda: _current_session_agent(),
    lambda agent, query, envelope: _agent_response_payload(agent, query, envelope),
))

# ---------------------------------------------------------------------------
# System Status API Endpoints
# ---------------------------------------------------------------------------

from frontend.routes.system import create_system_blueprint

app.register_blueprint(create_system_blueprint(
    lambda *args, **kwargs: _dispatch_tool_for_api(*args, **kwargs)
))


# ---------------------------------------------------------------------------
# Screenshot API Endpoints
# ---------------------------------------------------------------------------

from frontend.routes.screenshots import create_screenshots_blueprint

app.register_blueprint(create_screenshots_blueprint(
    lambda *args, **kwargs: _dispatch_tool_for_api(*args, **kwargs)
))


# ---------------------------------------------------------------------------
# FRIDAY Command and Quick Action API
# ---------------------------------------------------------------------------

from frontend.routes.command import create_command_blueprint

app.register_blueprint(create_command_blueprint(
    lambda: _agent_for_command(),
    lambda: _ensure_text_agent(),
    lambda agent, query, envelope: _agent_response_payload(agent, query, envelope),
    lambda *args, **kwargs: _dispatch_tool_for_api(*args, **kwargs),
))


# ---------------------------------------------------------------------------
# Search API Endpoints
# ---------------------------------------------------------------------------

from frontend.routes.search import create_search_blueprint

app.register_blueprint(create_search_blueprint(
    lambda *args, **kwargs: _dispatch_tool_for_api(*args, **kwargs),
    lambda: _ensure_text_agent(),
))

# ---------------------------------------------------------------------------
# Voice Trigger API
# ---------------------------------------------------------------------------

# Global voice state
_voice_state = {
    'listening': False,
    'transcription': '',
    'response': '',
    'last_ignored': None,
}
_voice_lock = threading.Lock()
_voice_agent = None


def _record_ignored_voice(raw_text: str, normalized_text: str, reason: str | None) -> None:
    """Store the latest ignored voice transcript for diagnostics."""
    with _voice_lock:
        _voice_state['transcription'] = normalized_text or raw_text
        _voice_state['response'] = ''
        _voice_state['last_ignored'] = {
            'raw_text': raw_text,
            'normalized_text': normalized_text,
            'reason': reason or 'unknown',
            'timestamp': datetime.now(timezone.utc).isoformat(),
        }


def _init_voice_agent():
    """Initialize FRIDAY agent once"""
    global _voice_agent
    if _voice_agent is None:
        try:
            from backend.agent.friday_agent import FridayAgent
            _voice_agent = FridayAgent()
            logger.info("Friday Agent loaded for voice mode")
        except Exception:
            logger.exception("Failed to load agent")

# ---------------------------------------------------------------------------
# TTS API Endpoints
# ---------------------------------------------------------------------------

from frontend.routes.tts import create_tts_blueprint

app.register_blueprint(create_tts_blueprint())


def _canonical_voice_state(pending: dict | None = None) -> str:
    with _voice_lock:
        listening = bool(_voice_state.get('listening'))
    if pending:
        return "pending-reply"
    try:
        from backend.core.tts import get_status
        tts = get_status()
        if tts.get('playing') or tts.get('barge_in_active'):
            return "speaking"
    except Exception:
        pass
    return "command-listening" if listening else "idle"


def _voice_state_snapshot() -> dict:
    with _voice_lock:
        return dict(_voice_state)


def _update_voice_state(transcription: str, response: str) -> None:
    with _voice_lock:
        _voice_state['transcription'] = transcription
        _voice_state['response'] = response


def _session_agents():
    return (globals().get('_voice_agent'), getattr(app, '_friday_agent', None))


# ---------------------------------------------------------------------------
# Voice API Endpoints
# ---------------------------------------------------------------------------

from frontend.routes.voice import create_voice_blueprint

app.register_blueprint(create_voice_blueprint(
    lambda: _init_voice_agent(),
    lambda: globals().get('_voice_agent'),
    lambda raw_text, normalized_text, reason: _record_ignored_voice(raw_text, normalized_text, reason),
    lambda transcription, response: _update_voice_state(transcription, response),
    lambda: _voice_state_snapshot(),
    lambda agent, query, envelope: _agent_response_payload(agent, query, envelope),
))


# ---------------------------------------------------------------------------
# Session API Endpoints
# ---------------------------------------------------------------------------

from frontend.routes.session import create_session_blueprint

app.register_blueprint(create_session_blueprint(
    lambda: _current_session_agent(),
    lambda: _voice_state_snapshot(),
    lambda pending=None: _canonical_voice_state(pending),
    lambda: _session_agents(),
))


# ---------------------------------------------------------------------------
# Health API Endpoints
# ---------------------------------------------------------------------------

from frontend.routes.health import create_health_blueprint

app.register_blueprint(create_health_blueprint(
    lambda: _settings_env_path(),
    lambda: _session_agents(),
    lambda: _voice_state_snapshot(),
    lambda pending=None: _canonical_voice_state(pending),
))


def _refresh_runtime_llm_settings(env_path: str) -> None:
    """Refresh cached LLM config/clients after settings are saved."""
    global _voice_agent

    from concurrent.futures import ThreadPoolExecutor

    def _reload_llm():
        try:
            from backend.config.llm_config import reload_llm_config
            reload_llm_config(env_path)
        except Exception:
            logger.warning("Could not reload LLM config", exc_info=True)

    def _reload_coding():
        try:
            from backend.config.coding_config import reload_coding_config
            reload_coding_config(env_path)
        except Exception:
            logger.warning("Could not reload coding config", exc_info=True)

    def _reset_llm_client():
        try:
            from backend.core.llm import reset_llm_client
            reset_llm_client()
        except Exception:
            logger.warning("Could not reset LLM client", exc_info=True)

    def _reload_model():
        try:
            from backend.core import model as model_module
            model_module.reload_model_config(env_path)
        except Exception:
            logger.warning("Could not reload model classifier config", exc_info=True)

    def _reset_coding():
        try:
            from backend.core.coding_agent import reset_coding_agent
            reset_coding_agent()
        except Exception:
            logger.warning("Could not reset coding agent", exc_info=True)

    with ThreadPoolExecutor(max_workers=5) as executor:
        executor.submit(_reload_llm)
        executor.submit(_reload_coding)
        executor.submit(_reset_llm_client)
        executor.submit(_reload_model)
        executor.submit(_reset_coding)

    if hasattr(app, '_friday_agent'):
        delattr(app, '_friday_agent')
    _voice_agent = None

# ---------------------------------------------------------------------------
# Settings API
# ---------------------------------------------------------------------------

from frontend.routes.config import create_config_blueprint

app.register_blueprint(create_config_blueprint(
    lambda: _settings_env_path(),
    lambda env_path: _refresh_runtime_llm_settings(env_path),
))

from frontend.routes.reminders import create_reminders_blueprint

app.register_blueprint(create_reminders_blueprint())

from frontend.routes.telemetry import create_telemetry_blueprint

app.register_blueprint(create_telemetry_blueprint())

from frontend.routes.code_stream import create_code_stream_blueprint

app.register_blueprint(create_code_stream_blueprint())

from frontend.routes.code_sandbox import create_code_sandbox_blueprint

app.register_blueprint(create_code_sandbox_blueprint())


# ---------------------------------------------------------------------------
# Factory Function
# ---------------------------------------------------------------------------

def create_app():
    """Create and return the Flask app"""
    # Warm up the agent eagerly so first request doesn't pay init cost
    _ensure_text_agent()
    return app

if __name__ == '__main__':
    app.run(host=dashboard_bind_host(), port=dashboard_bind_port(), debug=True)
