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
    from frontend import create_app
    app = create_app()
    app.run(host='0.0.0.0', port=9999, debug=False, threaded=True, use_reloader=False)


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
    time.sleep(2)
    
    # Verify server is running with retries
    import requests
    for i in range(10):
        try:
            r = requests.get('http://127.0.0.1:9999/api/system', timeout=2)
            if r.status_code == 200:
                print("Server ready!")
                break
        except Exception as e:
            if i < 9:
                time.sleep(1)
            else:
                print(f"Server check failed: {e}")
    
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
