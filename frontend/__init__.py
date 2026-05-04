"""
FRIDAY Web Dashboard - Flask Server
Provides REST API for system controls and serves the web dashboard
"""

import os
import threading
import json
import logging
import hmac
import secrets
import time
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
from backend.utils.voice_phrases import MEDIA_TOGGLE_COMMANDS, voice_phrase_policy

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
        'pending': envelope.get('pending'),
        'requires_reply': envelope.get('requires_reply', False),
        'interaction_type': envelope.get('interaction_type'),
        'choices': envelope.get('choices') or [],
        'artifacts': envelope.get('artifacts') or [],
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


def _settings_env_path() -> str:
    configured = os.getenv("FRIDAY_ENV_PATH")
    if configured:
        return configured
    return str(Path(__file__).resolve().parent.parent / ".env")


def _dashboard_cors_origins() -> list[str]:
    configured = os.getenv("FRIDAY_CORS_ORIGINS", "")
    origins = {
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    }
    for item in configured.split(","):
        origin = item.strip().rstrip("/")
        if origin:
            origins.add(origin)
    return sorted(origins)


_ALLOWED_CORS_ORIGINS = _dashboard_cors_origins()
_WRITE_METHODS = {"POST", "PUT", "PATCH", "DELETE"}
_WRITE_TOKEN_HEADER = "X-Friday-Write-Token"
_WRITE_TOKEN = os.getenv("FRIDAY_WRITE_TOKEN") or secrets.token_urlsafe(32)

# Create Flask app
app = Flask(__name__,
    template_folder='templates',
    static_folder='static'
)
app.config['SECRET_KEY'] = 'friday-dashboard-secret'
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


@app.route('/api/client-log', methods=['POST'])
def client_log():
    """Receive browser-side diagnostic events that are otherwise stuck in DevTools."""
    try:
        data = request.get_json(silent=True) or {}
        level_name = str(data.get("level") or "info").lower()
        event = str(data.get("event") or "client_event")[:80]
        details = data.get("details") or {}
        if not isinstance(details, dict):
            details = {"value": str(details)}

        safe_details = {
            str(key)[:60]: str(value)[:300]
            for key, value in details.items()
        }
        level = {
            "debug": logging.DEBUG,
            "info": logging.INFO,
            "warning": logging.WARNING,
            "error": logging.ERROR,
        }.get(level_name, logging.INFO)

        logger.log(level, "Client event=%s details=%s", event, safe_details)
        return jsonify({"success": True})
    except Exception as e:
        logger.exception("Client log error")
        return jsonify({"success": False, "error": str(e)}), 500

# ---------------------------------------------------------------------------
# System Status API Endpoints
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# System Status API Endpoints
# ---------------------------------------------------------------------------

@app.route('/api/system')
def get_system_stats():
    """Get current system stats"""
    try:
        from backend.tools.system import get_volume_level, get_brightness_level
        import psutil
        
        battery = psutil.sensors_battery()
        battery_percent = int(battery.percent) if battery else 0
        battery_plugged = battery.power_plugged if battery else False
        
        return jsonify({
            'success': True,
            'volume': get_volume_level(),
            'brightness': get_brightness_level(),
            'cpu': psutil.cpu_percent(),
            'ram': psutil.virtual_memory().percent,
            'battery': battery_percent,
            'battery_plugging': battery_plugged
        })
    except Exception as e:
        logger.exception("System stats error")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/volume', methods=['GET', 'POST'])
def handle_volume():
    """Get or set volume"""
    try:
        from backend.tools.system import adjust_volume, get_volume_level
        
        if request.method == 'POST':
            data = request.get_json() or {}
            level = data.get('level', 50)
            result = adjust_volume(level)
            return jsonify({'success': result.get('success'), 'volume': level})
        else:
            return jsonify({'volume': get_volume_level()})
    except Exception as e:
        logger.exception("Volume error")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/brightness', methods=['GET', 'POST'])
def handle_brightness():
    """Get or set brightness"""
    try:
        from backend.tools.system import adjust_brightness, get_brightness_level
        
        if request.method == 'POST':
            data = request.get_json() or {}
            level = data.get('level', 50)
            result = adjust_brightness(level)
            return jsonify({'success': result.get('success'), 'brightness': level})
        else:
            return jsonify({'brightness': get_brightness_level()})
    except Exception as e:
        logger.exception("Brightness error")
        return jsonify({'success': False, 'error': str(e)}), 500


# ---------------------------------------------------------------------------
# Screenshot API Endpoints
# ---------------------------------------------------------------------------

@app.route('/api/screenshots', methods=['GET'])
def get_screenshots():
    """Get list of all screenshots"""
    try:
        from backend.tools.screenshot import list_screenshots
        result = list_screenshots()
        return jsonify(result)
    except Exception as e:
        logger.exception("List screenshots error")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/screenshots/<int:screenshot_index>/thumbnail')
def get_screenshot_thumbnail(screenshot_index):
    """Get screenshot thumbnail as base64"""
    try:
        from backend.tools.screenshot import list_screenshots
        import base64
        import os
        
        result = list_screenshots()
        if not result.get("success") or not result.get("files"):
            return jsonify({'error': 'No screenshots'}), 404
        
        files = result["files"]
        if 0 < screenshot_index <= len(files):
            filepath = files[screenshot_index - 1].get("path")
            with open(filepath, 'rb') as f:
                img_data = base64.b64encode(f.read()).decode('utf-8')
            ext = os.path.splitext(filepath)[1].lower()
            mime = 'image/png' if ext == '.png' else 'image/jpeg'
            return jsonify({'success': True, 'data': f'data:{mime};base64,{img_data}'})
        return jsonify({'error': 'Screenshot not found'}), 404
    except Exception as e:
        logger.exception("Thumbnail error")
        return jsonify({'error': str(e)}), 500


@app.route('/api/screenshots/<int:screenshot_index>/open', methods=['POST'])
def open_screenshot_index(screenshot_index):
    """Open a specific screenshot by index"""
    try:
        from backend.tools.screenshot import list_screenshots, open_screenshot
        result = list_screenshots()
        if result.get("success") and result.get("files"):
            files = result["files"]
            if 0 < screenshot_index <= len(files):
                filename = files[screenshot_index - 1].get("name")
                open_result = open_screenshot(filename)
                return jsonify(open_result)
        return jsonify({'success': False, 'error': 'Screenshot not found'}), 404
    except Exception as e:
        logger.exception("Open screenshot error")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/screenshots/<int:screenshot_index>/delete', methods=['POST'])
def delete_screenshot_index(screenshot_index):
    """Delete a specific screenshot by index"""
    try:
        data = request.get_json(silent=True) or {}
        if not data.get("confirmed"):
            return jsonify({
                'success': False,
                'requires_confirmation': True,
                'error': 'Confirmation required to delete this screenshot',
            }), 409

        from backend.tools.screenshot import list_screenshots, delete_screenshot
        result = list_screenshots()
        if result.get("success") and result.get("files"):
            files = result["files"]
            if 0 < screenshot_index <= len(files):
                filename = files[screenshot_index - 1].get("name")
                delete_result = delete_screenshot(filename)
                return jsonify(delete_result)
        return jsonify({'success': False, 'error': 'Screenshot not found'}), 404
    except Exception as e:
        logger.exception("Delete screenshot error")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/screenshots/delete_all', methods=['POST'])
def delete_all_screenshots_api():
    """Delete all screenshots"""
    try:
        data = request.get_json(silent=True) or {}
        if not data.get("confirmed"):
            return jsonify({
                'success': False,
                'requires_confirmation': True,
                'error': 'Confirmation required to delete all screenshots',
            }), 409

        from backend.tools.screenshot import delete_all_screenshots
        result = delete_all_screenshots()
        return jsonify(result)
    except Exception as e:
        logger.exception("Delete all screenshots error")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/screenshots/latest', methods=['GET'])
def get_latest_screenshot():
    """Get latest screenshot info"""
    try:
        from backend.tools.screenshot import list_screenshots
        result = list_screenshots()
        if result.get("success") and result.get("files") and len(result["files"]) > 0:
            return jsonify({'success': True, 'latest': result["files"][0]})
        return jsonify({'success': False, 'error': 'No screenshots found'})
    except Exception as e:
        logger.exception("Latest screenshot error")
        return jsonify({'success': False, 'error': str(e)}), 500


# ---------------------------------------------------------------------------
# FRIDAY Command API
# ---------------------------------------------------------------------------
@app.route('/api/command', methods=['POST'])
def execute_command():
    """Execute a FRIDAY command"""
    try:
        data = request.get_json() or {}
        query = data.get('query', '')
        confirmed = data.get('confirmed', False)
        
        if not query:
            return jsonify({'success': False, 'error': 'Empty query'}), 400

        logger.info("Command request confirmed=%s query=%r", confirmed, query[:200])

        agent = _agent_for_command()

        from backend.utils.voice_normalization import is_tts_interrupt

        if is_tts_interrupt(query, source="text"):
            from backend.core.tts import get_status, stop_current

            tts_status = get_status()
            if not (tts_status.get('playing') or tts_status.get('barge_in_active')):
                envelope = agent.process_envelope(query, source="text")
                return jsonify(_agent_response_payload(agent, query, envelope))

            stop_current()
            return jsonify({
                'success': True,
                'query': query,
                'response': 'Stopping speech.',
                'text': 'Stopping speech.',
                'display': 'Stopping speech.',
                'speech': '',
                'intent': 'tts_interrupt',
                'status': 'completed',
                'pending': None,
                'requires_reply': False,
                'interaction_type': None,
                'choices': [],
                'artifacts': [],
                'interrupted_tts': True,
            })

        # Handle confirmed execution
        if confirmed:
            if getattr(agent, "has_pending_interaction", lambda: False)():
                envelope = agent.process_envelope("yes", source="text")
            else:
                from backend.utils.intent_router import route_simple_intents
                routes = route_simple_intents(query, source="text")
                if routes:
                    response = agent._handle_deterministic_routes(routes, confirmed=True)
                    intent = ", ".join(route.canonical_action for route in routes)
                else:
                    response = "Could not resolve command."
                    intent = "confirmed_unresolved"
                envelope = agent.build_response_envelope(query, response or "", intent)
        else:
            envelope = agent.process_envelope(query, source="text")

        return jsonify(_agent_response_payload(agent, query, envelope))
    except Exception as e:
        logger.exception("Command error")
        return jsonify({'success': False, 'error': str(e)}), 500

# ---------------------------------------------------------------------------
# Quick Actions API
# ---------------------------------------------------------------------------

@app.route('/api/action/<action>', methods=['POST'])
def execute_action(action):
    """Execute quick action"""
    try:
        # --- Sleep: route through agent so FRIDAY_SLEEP signal is returned ---
        if action == 'sleep':
            if not hasattr(app, '_friday_agent'):
                from backend.agent.friday_agent import FridayAgent
                app._friday_agent = FridayAgent()
            response = app._friday_agent.process("go to sleep")
            return jsonify({'success': True, 'response': response})

        # --- Clipboard: read and return content directly ---
        if action == 'copy':
            from backend.tools.clipboard import read_clipboard
            content = read_clipboard()
            if content:
                preview = content[:200]
                return jsonify({
                    'success': True,
                    'content': content,
                    'response': f"Clipboard: {preview}{'…' if len(content) > 200 else ''}",
                })
            return jsonify({'success': True, 'content': '', 'response': 'Clipboard is empty.'})

        # --- Camera: open the system Camera app ---
        if action == 'camera':
            from backend.tools.apps import open_app
            result = open_app('camera')
            return jsonify({
                'success': result.get('success', False),
                'response': 'Opening camera.' if result.get('success') else 'Could not open camera.',
            })

        from backend.tools.screenshot import take_screenshot
        from backend.tools.system import adjust_volume, adjust_brightness, get_volume_level, get_brightness_level

        actions = {
            'screenshot':     lambda: take_screenshot(),
            'volume_up':      lambda: adjust_volume(min(100, get_volume_level() + 10)),
            'volume_down':    lambda: adjust_volume(max(0, get_volume_level() - 10)),
            'brightness_up':  lambda: adjust_brightness(min(100, get_brightness_level() + 10)),
            'brightness_down': lambda: adjust_brightness(max(0, get_brightness_level() - 10)),
        }

        if action in actions:
            result = actions[action]()
            return jsonify({'success': result.get('success') if isinstance(result, dict) else True})

        return jsonify({'success': False, 'error': 'Unknown action'}), 400

    except Exception as e:
        logger.exception("Action error")
        return jsonify({'success': False, 'error': str(e)}), 500


# ---------------------------------------------------------------------------
# Search API Endpoints
# ---------------------------------------------------------------------------

@app.route('/api/search', methods=['POST'])
def api_search():
    """Execute search and return structured results"""
    try:
        from backend.tools.search import search, image_search, file_search
        
        data = request.get_json() or {}
        query = data.get('query', '')
        kind = data.get('kind', 'web')  # web, image, file, video
        max_results = data.get('max_results', 5)
        
        if not query:
            return jsonify({'success': False, 'error': 'Empty query'}), 400

        logger.info(
            "Search request kind=%s max_results=%s query=%r",
            kind,
            max_results,
            query[:200],
        )
        
        # Perform search based on kind
        if kind == 'image':
            result = image_search(query, max_results=max_results)
        elif kind == 'file':
            result = file_search(query, max_results=max_results)
        elif kind == 'video':
            result = search(query, kind='video', provider='ddg', max_results=max_results)
        else:
            result = search(query, kind='web', max_results=max_results)
        
        # Store in cache for download
        if result.get('success') and result.get('results'):
            from backend.core.session_memory import get_session_memory
            get_session_memory().remember_search_results(query, result.get('results', []))
        
        return jsonify({
            'success': result.get('success', False),
            'query': query,
            'kind': kind,
            'results': result.get('results', []),
            'count': len(result.get('results', []))
        })
    except Exception as e:
        logger.exception("Search API error")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/results', methods=['GET'])
def api_get_results():
    """Get cached search/download results"""
    try:
        from backend.tools.downloader import get_download_cache
        from backend.agent.friday_agent import FridayAgent
        
        # Get from agent's last search
        if not hasattr(app, '_friday_agent') or app._friday_agent is None:
            app._friday_agent = FridayAgent()
        
        agent = app._friday_agent
        search_results = getattr(agent, '_last_search_results', []) or []
        download_results = get_download_cache() or []
        
        # Use search results if available, otherwise download cache
        results = search_results if search_results else download_results
        
        return jsonify({
            'success': True,
            'results': results,
            'count': len(results)
        })
    except Exception as e:
        logger.exception("Results API error")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/results/<int:result_index>/open', methods=['POST'])
def api_open_result(result_index):
    """Open a specific result by index in browser"""
    try:
        from backend.tools.downloader import get_download_cache
        from backend.agent.friday_agent import FridayAgent
        import webbrowser
        
        # Get agent
        if not hasattr(app, '_friday_agent') or app._friday_agent is None:
            app._friday_agent = FridayAgent()
        
        agent = app._friday_agent
        results = getattr(agent, '_last_search_results', []) or get_download_cache()
        
        if not results or result_index < 1 or result_index > len(results):
            return jsonify({'success': False, 'error': 'Result not found'}), 404
        
        result = results[result_index - 1]
        url = result.get('href') or result.get('url')
        
        if url:
            webbrowser.open(url)
            return jsonify({
                'success': True,
                'index': result_index,
                'title': result.get('title'),
                'url': url
            })
        return jsonify({'success': False, 'error': 'No URL'}), 404
    except Exception as e:
        logger.exception("Open result API error")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/results/<int:result_index>/download', methods=['POST'])
def api_download_result(result_index):
    """Download a specific result by index"""
    try:
        from backend.tools.downloader import download_from_cache
        from backend.tools.downloader import get_download_cache
        from backend.agent.friday_agent import FridayAgent
        
        # Get agent
        if not hasattr(app, '_friday_agent') or app._friday_agent is None:
            app._friday_agent = FridayAgent()
        
        agent = app._friday_agent
        results = getattr(agent, '_last_search_results', []) or get_download_cache()
        
        if not results or result_index < 1 or result_index > len(results):
            return jsonify({'success': False, 'error': 'Result not found'}), 404
        
        # Use the download cache mechanism
        result = download_from_cache(result_index)
        
        if result.get('success'):
            agent._last_downloaded_path = result.get('path')
            return jsonify({
                'success': True,
                'index': result_index,
                'filename': result.get('filename'),
                'path': result.get('path')
            })
        return jsonify({'success': False, 'error': result.get('error', 'Download failed')}), 500
    except Exception as e:
        logger.exception("Download result API error")
        return jsonify({'success': False, 'error': str(e)}), 500

# ---------------------------------------------------------------------------
# Voice Trigger API
# ---------------------------------------------------------------------------

# Global voice state
_voice_state = {
    'listening': False,
    'transcription': '',
    'response': ''
}
_voice_lock = threading.Lock()
_voice_agent = None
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

@app.route('/api/voice/process', methods=['POST'])
def process_voice_command():
    """Process voice command (triggered from frontend's continuous listening)"""
    global _voice_state
    
    try:
        data = request.get_json() or {}
        query = data.get('transcription', '').strip()
        sensitivity = int(data.get('sensitivity', 5))
        voice = (data.get('voice') or '').strip() or None
        
        if not query:
            return jsonify({'success': False, 'error': 'No transcription'}), 400

        from backend.utils.voice_normalization import analyze_transcript, is_tts_interrupt

        analysis = analyze_transcript(query, mode='command', sensitivity=sensitivity)
        normalized_query = analysis.normalized_text or query
        if is_tts_interrupt(normalized_query, source='voice'):
            from backend.core.tts import get_status, stop_current

            tts_status = get_status()
            if not (tts_status.get('playing') or tts_status.get('barge_in_active')):
                pending_agent_reply = bool(
                    _voice_agent is not None
                    and getattr(_voice_agent, "has_pending_interaction", lambda: False)()
                )
                if normalized_query in MEDIA_TOGGLE_COMMANDS:
                    pass
                elif pending_agent_reply:
                    pass
                else:
                    return jsonify({
                        'success': True,
                        'ignored': True,
                        'reason': 'tts_not_active',
                        'normalized': normalized_query,
                        'pending': _voice_agent.pending_interaction_snapshot() if _voice_agent is not None else None,
                        'choices': [],
                    })
            else:
                stop_current()
                with _voice_lock:
                    _voice_state['transcription'] = normalized_query
                    _voice_state['response'] = 'Stopping speech.'
                return jsonify({
                    'success': True,
                    'query': normalized_query,
                    'response': 'Stopping speech.',
                    'text': 'Stopping speech.',
                    'display': 'Stopping speech.',
                    'speech': '',
                    'intent': 'tts_interrupt',
                    'status': 'completed',
                    'pending': None,
                    'requires_reply': False,
                    'interaction_type': None,
                    'choices': [],
                    'artifacts': [],
                    'interrupted_tts': True,
                })

        # Initialize agent before noise filtering so short replies
        # ("yes", "no", "file", "paste here") can reach pending interactions.
        _init_voice_agent()

        has_pending_confirmation = bool(
            _voice_agent is not None
            and getattr(_voice_agent, "has_pending_confirmation", lambda: False)()
        )
        has_pending_interaction = bool(
            _voice_agent is not None
            and getattr(
                _voice_agent,
                "has_pending_interaction",
                getattr(_voice_agent, "has_pending_confirmation", lambda: False),
            )()
        )
        confirmation_reply = None
        if has_pending_confirmation and _voice_agent is not None:
            confirmation_reply = _voice_agent.parse_confirmation_response(
                analysis.normalized_text or query
            )

        if analysis.should_ignore and confirmation_reply is None and not has_pending_interaction:
            return jsonify({
                'success': True,
                'ignored': True,
                'reason': analysis.ignore_reason,
                'normalized': analysis.normalized_text,
                'pending': _voice_agent.pending_interaction_snapshot() if _voice_agent is not None else None,
                'choices': [],
            })
        
        if _voice_agent is None:
            return jsonify({'success': False, 'error': 'Agent not available'}), 500
        
        # Process the command
        logger.info("Processing voice command: %r", (analysis.normalized_text or "")[:200])

        from backend.core.tts import voice_context

        with voice_context(voice):
            envelope = _voice_agent.process_envelope(analysis.normalized_text, source="voice")
            response = envelope.get('text', '')
            speech_text = envelope.get('speech') or response

            with _voice_lock:
                _voice_state['transcription'] = analysis.normalized_text
                _voice_state['response'] = response

            # Try to speak the response.
            # Skip when the agent already triggered TTS internally (e.g. speak_full())
            # to avoid overwriting _last_full_response and double-queueing audio.
            _NO_SPEAK_RESPONSES = {"Reading the full response.", "There is no previous response to read."}
            if speech_text and response not in _NO_SPEAK_RESPONSES:
                try:
                    from backend.core.tts import speak
                    speak(speech_text, voice=voice)
                except Exception as e:
                    logger.warning("TTS failed: %s", e, exc_info=True)

        return jsonify(_agent_response_payload(_voice_agent, analysis.normalized_text, envelope))
        
    except Exception as e:
        logger.exception("Voice process error")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tts', methods=['POST'])
def tts_endpoint():
    """Speak text using the configured local-first TTS provider."""
    try:
        data = request.get_json() or {}
        text = data.get('text', '')
        voice = data.get('voice')
        provider = data.get('provider')
        
        if not text:
            return jsonify({'success': False, 'error': 'No text provided'}), 400

        logger.info("TTS request chars=%d provider=%s voice=%s", len(text), provider, voice)
        
        from backend.core.tts import speak
        request_id = speak(text, voice=voice, provider=provider)
        
        return jsonify({'success': True, 'request_id': request_id})
    except Exception as e:
        logger.exception("TTS error")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/tts/stop', methods=['POST'])
def tts_stop():
    """Stop TTS playback"""
    try:
        from backend.core.tts import stop_current
        stop_current()
        return jsonify({'success': True})
    except Exception as e:
        logger.exception("TTS stop error")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/tts/barge-in', methods=['POST'])
def tts_barge_in():
    """Temporarily pause TTS playback so a stop phrase can cut through."""
    try:
        data = request.get_json(silent=True) or {}
        hold_ms = int(data.get('hold_ms', 1200))

        from backend.core.tts import request_barge_in

        status = request_barge_in(hold_ms=hold_ms)
        return jsonify({'success': True, **status})
    except Exception as e:
        logger.exception("TTS barge-in error")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/tts/status')
def tts_status():
    """Get current TTS playback state."""
    try:
        from backend.core.tts import get_status
        return jsonify({'success': True, **get_status()})
    except Exception as e:
        logger.exception("TTS status error")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/voices')
def list_tts_voices():
    """Return the curated voice catalog."""
    try:
        from backend.core.tts import get_voices
        return jsonify({
            'success': True,
            **get_voices(),
            'voice_phrase_policy': voice_phrase_policy(),
        })
    except Exception as e:
        logger.exception("Voices error")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/voice/normalize', methods=['POST'])
def normalize_voice_text():
    """Normalize browser STT text using the shared backend rules."""
    try:
        data = request.get_json() or {}
        text = data.get('text', '')
        mode = data.get('mode', 'command')
        sensitivity = int(data.get('sensitivity', 5))
        tts_reference_text = data.get('tts_reference_text', '')

        from backend.utils.voice_normalization import (
            analyze_transcript,
            is_probable_tts_echo,
            is_tts_interrupt,
        )

        analysis = analyze_transcript(text, mode=mode, sensitivity=sensitivity)
        confirmation_response = None
        confirmation_pending = False
        pending_interaction = False
        pending_snapshot = None
        if mode == "command":
            _init_voice_agent()
            confirmation_pending = bool(
                _voice_agent is not None
                and getattr(_voice_agent, "has_pending_confirmation", lambda: False)()
            )
            pending_interaction = bool(
                _voice_agent is not None
                and getattr(
                    _voice_agent,
                    "has_pending_interaction",
                    getattr(_voice_agent, "has_pending_confirmation", lambda: False),
                )()
            )
            if confirmation_pending and _voice_agent is not None:
                parsed_confirmation = _voice_agent.parse_confirmation_response(
                    analysis.normalized_text or text
                )
                if parsed_confirmation is True:
                    confirmation_response = "affirmative"
                elif parsed_confirmation is False:
                    confirmation_response = "negative"
            if _voice_agent is not None and hasattr(_voice_agent, "pending_interaction_snapshot"):
                pending_snapshot = _voice_agent.pending_interaction_snapshot()

        should_ignore = analysis.should_ignore
        ignore_reason = analysis.ignore_reason
        if confirmation_response is not None or pending_interaction:
            should_ignore = False
            ignore_reason = None

        return jsonify({
            'success': True,
            'raw_text': analysis.raw_text,
            'normalized_text': analysis.normalized_text,
            'should_ignore': should_ignore,
            'ignore_reason': ignore_reason,
            'wake_word_detected': analysis.wake_word_detected,
            'interrupt_detected': is_tts_interrupt(analysis.normalized_text or text, source='voice'),
            'probable_tts_echo': is_probable_tts_echo(text, tts_reference_text, source='voice'),
            'confirmation_pending': confirmation_pending or pending_interaction,
            'pending_interaction': pending_interaction,
            'pending': pending_snapshot,
            'choices': (pending_snapshot or {}).get('choices', []),
            'confirmation_response': confirmation_response,
        })
    except Exception as e:
        logger.exception("Voice normalize error")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/voice/status')
def get_voice_status():
    """Get voice status"""
    with _voice_lock:
        return jsonify(_voice_state)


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


@app.route('/api/session/state', methods=['GET'])
def get_session_state():
    """Return current voice/listening, pending dialog, and local assistant state."""
    try:
        from backend.core.assistant_state import get_assistant_state

        agent = _current_session_agent()
        pending = (
            agent.pending_interaction_snapshot()
            if agent is not None and hasattr(agent, 'pending_interaction_snapshot')
            else None
        )
        with _voice_lock:
            voice_state = dict(_voice_state)
        canonical_state = _canonical_voice_state(pending)
        assistant_snapshot = get_assistant_state().snapshot()
        return jsonify({
            'success': True,
            'voice': voice_state,
            'voice_state': canonical_state,
            'pending': pending,
            'requires_reply': bool(pending),
            'choices': (pending or {}).get('choices', []),
            'last_action': assistant_snapshot.get('last_action') or {},
            'assistant_state': assistant_snapshot,
        })
    except Exception as e:
        logger.exception("Session state error")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/health', methods=['GET'])
def get_health():
    """Return local diagnostics for the app-window dashboard."""
    try:
        from dotenv import load_dotenv
        from backend.config import get_llm_config
        from backend.core.tts import get_voices
        from backend.tools.automation import resolve_tesseract_command
        from backend.utils.audio_ducking import get_windows_audio_ducking_status
        import requests
        import shutil

        env_path = _settings_env_path()
        load_dotenv(env_path, override=True)

        llm = get_llm_config()
        llm_info = {
            'provider': llm.provider,
            'model': llm.model,
            'endpoint': llm.endpoint,
            'reachable': False,
        }
        if llm.endpoint:
            try:
                headers = {'Authorization': f'Bearer {llm.api_key}'} if llm.api_key else {}
                response = requests.get(f"{llm.endpoint.rstrip('/')}/models", headers=headers, timeout=1.5)
                llm_info['reachable'] = response.status_code < 500
                llm_info['status_code'] = response.status_code
            except Exception as exc:
                llm_info['error'] = str(exc)

        try:
            tts_info = get_voices()
            tts_info['available'] = bool(tts_info.get('voices'))
        except Exception as exc:
            tts_info = {'available': False, 'error': str(exc)}

        configured_tesseract = resolve_tesseract_command()
        detected_tesseract = configured_tesseract or shutil.which('tesseract')
        tesseract_info = {
            'configured_path': configured_tesseract or '',
            'detected_path': detected_tesseract or '',
            'available': bool(detected_tesseract and Path(detected_tesseract).exists()) if detected_tesseract else False,
        }

        agent = None
        for candidate in (globals().get('_voice_agent'), getattr(app, '_friday_agent', None)):
            if candidate is not None:
                agent = candidate
                if getattr(candidate, 'has_pending_interaction', lambda: False)():
                    break
        pending = (
            agent.pending_interaction_snapshot()
            if agent is not None and hasattr(agent, 'pending_interaction_snapshot')
            else None
        )

        return jsonify({
            'success': True,
            'voice_state': _canonical_voice_state(pending),
            'llm': llm_info,
            'tts': tts_info,
            'tesseract': tesseract_info,
            'audio_ducking': get_windows_audio_ducking_status(),
            'pending': pending,
        })
    except Exception as e:
        logger.exception("Health error")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/session/clear-pending', methods=['POST'])
def clear_pending_session():
    """Clear pending confirmations or choices for text and voice agents."""
    try:
        cleared = False
        for agent in (globals().get('_voice_agent'), getattr(app, '_friday_agent', None)):
            if agent is not None and hasattr(agent, 'clear_pending_interaction'):
                agent.clear_pending_interaction()
                cleared = True
        return jsonify({'success': True, 'cleared': cleared})
    except Exception as e:
        logger.exception("Clear pending session error")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/history', methods=['GET'])
def get_command_history():
    """Return backend-backed command history."""
    try:
        from backend.core.session_memory import get_session_memory

        limit = int(request.args.get('limit', 50))
        history = get_session_memory().recent_interactions(limit=limit)
        return jsonify({'success': True, 'history': history})
    except Exception as e:
        logger.exception("History API error")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/artifacts', methods=['GET'])
def get_artifacts():
    """Return recent searches, downloads, screenshots, and generated files."""
    try:
        from backend.core.assistant_state import get_assistant_state

        artifacts = get_assistant_state().snapshot().get('artifacts', [])
        return jsonify({'success': True, 'artifacts': artifacts})
    except Exception as e:
        logger.exception("Artifacts API error")
        return jsonify({'success': False, 'error': str(e)}), 500


# ---------------------------------------------------------------------------
# Models proxy — fetches /models from whatever base URL is provided/saved
# ---------------------------------------------------------------------------

@app.route('/api/models', methods=['GET'])
def get_models():
    """Proxy /models from the configured (or supplied) LLM endpoint."""
    try:
        import os, requests as _req
        from dotenv import load_dotenv
        load_dotenv(override=True)

        base_url = request.args.get('url', '').rstrip('/')
        if not base_url:
            base_url = os.getenv('LLM_ENDPOINT', os.getenv('OPENAI_API_BASE', 'http://localhost:1234/v1')).rstrip('/')

        api_key = (
            request.headers.get('X-LLM-API-Key')
            or os.getenv('LLM_API_KEY', os.getenv('OPENAI_API_KEY', ''))
        )
        headers = {'Authorization': f'Bearer {api_key}'} if api_key else {}

        resp = _req.get(f'{base_url}/models', headers=headers, timeout=10)
        resp.raise_for_status()
        return jsonify(resp.json())
    except Exception as e:
        logger.warning("Models fetch failed: %s", e)
        return jsonify({'data': [], 'error': str(e)}), 200


# ---------------------------------------------------------------------------
# Settings API
# ---------------------------------------------------------------------------

def _refresh_runtime_llm_settings(env_path: str) -> None:
    """Refresh cached LLM config/clients after settings are saved."""
    global _voice_agent

    try:
        from backend.config.llm_config import reload_llm_config
        reload_llm_config(env_path)
    except Exception:
        logger.warning("Could not reload LLM config", exc_info=True)

    try:
        from backend.config.coding_config import reload_coding_config
        reload_coding_config(env_path)
    except Exception:
        logger.warning("Could not reload coding config", exc_info=True)

    try:
        from backend.core.llm import reset_llm_client
        reset_llm_client()
    except Exception:
        logger.warning("Could not reset LLM client", exc_info=True)

    try:
        from backend.core import model as model_module
        model_module.reload_model_config(env_path)
    except Exception:
        logger.warning("Could not reload model classifier config", exc_info=True)

    try:
        from backend.core.coding_agent import reset_coding_agent
        reset_coding_agent()
    except Exception:
        logger.warning("Could not reset coding agent", exc_info=True)

    if hasattr(app, '_friday_agent'):
        delattr(app, '_friday_agent')
    _voice_agent = None

@app.route('/api/settings', methods=['GET'])
def get_settings():
    """Get current settings"""
    try:
        from dotenv import load_dotenv
        from backend.utils.env_file import mask_secret, read_env_values

        env_path = _settings_env_path()
        load_dotenv(env_path, override=True)
        env_values = read_env_values(env_path)
        api_key = (
            env_values.get('LLM_API_KEY')
            or env_values.get('OPENAI_API_KEY')
            or os.getenv('LLM_API_KEY', os.getenv('OPENAI_API_KEY', ''))
        )

        return jsonify({
            'success': True,
            'api_endpoint': env_values.get('LLM_ENDPOINT') or os.getenv('LLM_ENDPOINT', os.getenv('OPENAI_API_BASE', 'http://localhost:1234/v1')),
            'has_api_key': bool(api_key),
            'api_key_preview': mask_secret(api_key),
            'model_name': env_values.get('LLM_MODEL') or os.getenv('LLM_MODEL', os.getenv('MODEL_NAME', 'qwen2.5-1.5b-instruct')),
            'coding_model': env_values.get('CODING_MODEL') or os.getenv('CODING_MODEL', ''),
        })
    except Exception as e:
        logger.exception("Get settings error")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/settings', methods=['POST'])
def update_settings():
    """Update LLM settings"""
    try:
        from dotenv import load_dotenv
        from backend.utils.env_file import update_env_values

        load_dotenv(override=True)

        data = request.get_json() or {}
        api_endpoint = (data.get('api_endpoint') or '').strip()
        api_key = data.get('api_key')
        api_key = api_key.strip() if isinstance(api_key, str) else ''
        model_name = (data.get('model_name') or '').strip()
        coding_model = (data.get('coding_model') or '').strip()
        clear_api_key = bool(data.get('clear_api_key'))

        env_path = _settings_env_path()
        updates = {}
        remove_keys: set[str] = set()
        if api_endpoint:
            updates['LLM_ENDPOINT'] = api_endpoint
            updates['OPENAI_API_BASE'] = api_endpoint
            updates['CODING_ENDPOINT'] = api_endpoint
        if clear_api_key:
            remove_keys.update({'LLM_API_KEY', 'OPENAI_API_KEY', 'CODING_API_KEY'})
        elif api_key:
            updates['LLM_API_KEY'] = api_key
            updates['OPENAI_API_KEY'] = api_key
            updates['CODING_API_KEY'] = api_key
        if model_name:
            updates['LLM_MODEL'] = model_name
            updates['MODEL_NAME'] = model_name
        if coding_model:
            updates['CODING_MODEL'] = coding_model

        update_env_values(env_path, updates, remove_keys=remove_keys)

        # Reload for current session
        load_dotenv(env_path, override=True)
        _refresh_runtime_llm_settings(env_path)

        return jsonify({'success': True, 'runtime_reloaded': True})
    except Exception as e:
        logger.exception("Update settings error")
        return jsonify({'success': False, 'error': str(e)}), 500


# ---------------------------------------------------------------------------
# Factory Function
# ---------------------------------------------------------------------------

def create_app():
    """Create and return the Flask app"""
    return app

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5173, debug=True)
