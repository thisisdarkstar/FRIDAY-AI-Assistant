import os
import psutil
import pygetwindow as gw
import win32gui
import win32process
import win32con

def test_close():
    # 1. Check pygetwindow
    print("PyGetWindow all windows:")
    for w in gw.getAllWindows():
        if w.title.strip():
            print(f" - [{w.title}] (visible={w.visible}, active={w.isActive})")

    # 2. Check process names matching Explorer, Notepad, Chrome, etc.
    print("\nMatching processes:")
    for p in psutil.process_iter(['pid', 'name']):
        try:
            pname = p.info['name'].lower()
            if any(x in pname for x in ['explorer', 'notepad', 'chrome', 'whatsapp', 'calc', 'msedge']):
                print(f" - PID {p.info['pid']}: {p.info['name']}")
        except Exception:
            pass

if __name__ == "__main__":
    test_close()
