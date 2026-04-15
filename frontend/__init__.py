"""
FRIDAY Web Dashboard - Flask Server
Provides REST API for system controls and serves the web dashboard
"""

import os
import threading
import json
import logging
from flask import Flask, render_template, jsonify, request
from flask_cors import CORS

logger = logging.getLogger(__name__)

# Create Flask app
app = Flask(__name__,
    template_folder='templates',
    static_folder='static'
)
app.config['SECRET_KEY'] = 'friday-dashboard-secret'

# Enable CORS
CORS(app)

# ---------------------------------------------------------------------------
# HTML Template Route
# ---------------------------------------------------------------------------

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html')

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
        logger.error(f"System stats error: {e}")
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
        logger.error(f"Volume error: {e}")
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
        logger.error(f"Brightness error: {e}")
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
        
        if not query:
            return jsonify({'success': False, 'error': 'Empty query'}), 400
        
        # Import and use FRIDAY agent
        from backend.agent.friday_agent import FridayAgent
        
        # Create agent if not exists
        if not hasattr(app, '_friday_agent'):
            app._friday_agent = FridayAgent()
        
        response = app._friday_agent.process(query)
        
        return jsonify({
            'success': True,
            'query': query,
            'response': response
        })
    except Exception as e:
        logger.error(f"Command error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

# ---------------------------------------------------------------------------
# Quick Actions API
# ---------------------------------------------------------------------------

@app.route('/api/action/<action>')
def execute_action(action):
    """Execute quick action"""
    try:
        from backend.tools.screenshot import take_screenshot
        from backend.tools.system import adjust_volume, adjust_brightness, get_volume_level, get_brightness_level
        
        actions = {
            'screenshot': lambda: take_screenshot(),
            'volume_up': lambda: adjust_volume(min(100, get_volume_level() + 10)),
            'volume_down': lambda: adjust_volume(max(0, get_volume_level() - 10)),
            'brightness_up': lambda: adjust_brightness(min(100, get_brightness_level() + 10)),
            'brightness_down': lambda: adjust_brightness(max(0, get_brightness_level() - 10)),
            'camera': lambda: {'success': True},  # Placeholder - would open camera app
        }
        
        if action in actions:
            result = actions[action]()
            return jsonify({'success': result.get('success') if isinstance(result, dict) else True})
        else:
            return jsonify({'success': False, 'error': 'Unknown action'}), 400
            
    except Exception as e:
        logger.error(f"Action error: {e}")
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
        except Exception as e:
            logger.error(f"Failed to load agent: {e}")

@app.route('/api/voice/process', methods=['POST'])
def process_voice_command():
    """Process voice command (triggered from frontend's continuous listening)"""
    global _voice_state
    
    try:
        data = request.get_json() or {}
        query = data.get('transcription', '').strip()
        
        if not query:
            return jsonify({'success': False, 'error': 'No transcription'}), 400
        
        # Initialize agent if needed
        _init_voice_agent()
        
        if _voice_agent is None:
            return jsonify({'success': False, 'error': 'Agent not available'}), 500
        
        # Process the command
        logger.info(f"Processing voice command: {query}")
        
        response = _voice_agent.process(query)
        
        with _voice_lock:
            _voice_state['transcription'] = query
            _voice_state['response'] = response
        
        # Try to speak the response
        try:
            from backend.core.tts import speak
            speak(response, gender="female")
        except Exception as e:
            logger.warning(f"TTS failed: {e}")
        
        return jsonify({
            'success': True,
            'query': query,
            'response': response
        })
        
    except Exception as e:
        logger.error(f"Voice process error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tts', methods=['POST'])
def tts_endpoint():
    """Use edge-tts for better quality voice output"""
    try:
        data = request.get_json() or {}
        text = data.get('text', '')
        voice = data.get('voice', 'en-US-AriaNeural')
        
        if not text:
            return jsonify({'success': False, 'error': 'No text provided'}), 400
        
        from backend.core.tts import speak
        speak(text, voice=voice)
        
        return jsonify({'success': True})
    except Exception as e:
        logger.error(f"TTS error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/tts/stop', methods=['POST'])
def tts_stop():
    """Stop TTS playback"""
    try:
        from backend.core.tts import stop
        stop()
        return jsonify({'success': True})
    except Exception as e:
        logger.error(f"TTS stop error: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@app.route('/api/voice/status')
def get_voice_status():
    """Get voice status"""
    with _voice_lock:
        return jsonify(_voice_state)


# ---------------------------------------------------------------------------
# Settings API
# ---------------------------------------------------------------------------

@app.route('/api/settings', methods=['GET'])
def get_settings():
    """Get current settings"""
    try:
        import os
        from dotenv import load_dotenv
        load_dotenv()
        
        return jsonify({
            'api_endpoint': os.getenv('OPENAI_API_BASE', 'http://localhost:1234/v1'),
            'model_name': os.getenv('MODEL_NAME', 'qwen2.5-1.5b-instruct'),
        })
    except Exception as e:
        logger.error(f"Get settings error: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/settings', methods=['POST'])
def update_settings():
    """Update LLM settings"""
    try:
        from dotenv import load_dotenv
        import os
        
        load_dotenv()
        
        data = request.get_json() or {}
        api_endpoint = data.get('api_endpoint', '')
        model_name = data.get('model_name', '')
        
        # Update .env file
        env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
        
        # Read existing env
        env_vars = {}
        if os.path.exists(env_path):
            with open(env_path, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, val = line.split('=', 1)
                        env_vars[key] = val
        
        # Update with new values
        if api_endpoint:
            env_vars['OPENAI_API_BASE'] = api_endpoint
        if model_name:
            env_vars['MODEL_NAME'] = model_name
            
        # Write back
        with open(env_path, 'w') as f:
            for key, val in env_vars.items():
                f.write(f"{key}={val}\n")
        
        # Reload for current session
        load_dotenv()
        
        return jsonify({'success': True})
    except Exception as e:
        logger.error(f"Update settings error: {e}")
        return jsonify({'error': str(e)}), 500


# ---------------------------------------------------------------------------
# Factory Function
# ---------------------------------------------------------------------------

def create_app():
    """Create and return the Flask app"""
    return app

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5173, debug=True)