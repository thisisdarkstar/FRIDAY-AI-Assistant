"""
FRIDAY Desktop - Opens Chrome in app mode
"""

import os
import sys
import threading
import time

# Redirect stderr to suppress Win32 warnings (these come from pycaw/comtypes directly)
_stderr_fd = sys.stderr.fileno()
devnull = open(os.devnull, 'w')
sys.stderr = devnull

_project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'

def start_flask():
    try:
        from frontend import create_app
        app = create_app()
        from werkzeug.serving import make_server
        server = make_server('0.0.0.0', 9999, app, threaded=True)
        print(f"[Flask] Listening on 0.0.0.0:9999")
        server.serve_forever()
    except Exception as exc:
        import traceback
        print(f"[FATAL] Flask server error: {exc}")
        traceback.print_exc()


def main():
    print("="*50)
    print("FRIDAY AI - DESKTOP MODE")
    print("="*50)
    print("\nType 'stop' or 'exit' to quit\n")

    from backend.utils.app_window import open_app_window, prepare_app_window_environment

    ducking_status = prepare_app_window_environment()
    if ducking_status.get("changed"):
        print("Disabled Windows communications audio ducking for this user.")
    elif not ducking_status.get("success"):
        print(f"Could not update Windows audio ducking setting: {ducking_status.get('error')}")
    
    # Start Flask
    print("Starting server...")
    flask_thread = threading.Thread(target=start_flask, daemon=True)
    flask_thread.start()
    time.sleep(1)

    # Verify server is running with retries
    import requests
    server_ready = False
    for i in range(15):
        try:
            r = requests.get('http://127.0.0.1:9999/api/system', timeout=2)
            if r.status_code == 200:
                print("Server ready!")
                server_ready = True
                break
        except requests.ConnectionError:
            if i < 14:
                time.sleep(1)
        except Exception as e:
            if i < 14:
                time.sleep(1)
            else:
                print(f"[ERROR] Server check failed: {e}")

    if not server_ready:
        print("[ERROR] Could not start server. Is port 9999 already in use?")
        return
    
    print("Opening FRIDAY in desktop mode...\n")
    
    # Open Chrome in app mode
    try:
        open_app_window('http://localhost:9999', new_window=True)
        print("FRIDAY desktop is now open!")
        
        # Keep server running, listen for quit command
        while True:
            user_input = input().strip().lower()
            if user_input in ['stop', 'exit', 'quit']:
                print("\nStopping FRIDAY...")
                break
            time.sleep(0.5)
            
    except Exception as e:
        print(f"Error: {e}")
    
    print("\nExiting...")


if __name__ == "__main__":
    main()
