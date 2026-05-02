"""
FRIDAY Desktop - Opens Chrome in app mode
"""

import os
import sys
import threading
import time
import subprocess

# Redirect stderr to suppress Win32 warnings (these come from pycaw/comtypes directly)
_stderr_fd = sys.stderr.fileno()
devnull = open(os.devnull, 'w')
sys.stderr = devnull

_project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _project_root not in sys.path:
    sys.path.insert(0, _project_root)

os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = '1'

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"


def start_flask():
    from frontend import create_app
    app = create_app()
    app.run(host='0.0.0.0', port=5173, debug=False, threaded=True, use_reloader=False)


def main():
    print("="*50)
    print("FRIDAY AI - DESKTOP MODE")
    print("="*50)
    print("\nType 'stop' or 'exit' to quit\n")

    from backend.utils.audio_ducking import ensure_windows_audio_ducking_disabled

    ducking_status = ensure_windows_audio_ducking_disabled()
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
            r = requests.get('http://127.0.0.1:5173/api/system', timeout=2)
            if r.status_code == 200:
                print("Server ready!")
                break
        except Exception as e:
            if i < 9:
                time.sleep(1)
            else:
                print(f"Server check failed: {e}")
    
    # Check if Chrome exists
    if not os.path.exists(CHROME_PATH):
        print(f"Chrome not found at {CHROME_PATH}")
        print("Trying Edge instead...")
        edge_path = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
        if os.path.exists(edge_path):
            chrome_cmd = [
                edge_path,
                "--app=http://localhost:5173",
                "--disable-features=WebRtcAllowInputVolumeAdjustment",
            ]
        else:
            print("No browser found. Please open http://localhost:5173 manually.")
            return
    else:
        chrome_cmd = [
            CHROME_PATH,
            "--app=http://localhost:5173",
            "--new-window",
            "--disable-features=WebRtcAllowInputVolumeAdjustment",
        ]
    
    print("Opening FRIDAY in desktop mode...\n")
    
    # Open Chrome in app mode
    try:
        subprocess.Popen(chrome_cmd)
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
