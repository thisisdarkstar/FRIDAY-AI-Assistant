import pygetwindow as gw
import win32gui
import win32con
import psutil

def list_open_windows():
    print("=== Open Windows ===")
    for w in gw.getAllWindows():
        if w.title and w.visible and w.width > 50 and w.height > 50:
            print(f"Title: '{w.title}' | HWND: {w._hWnd} | Active: {w.isActive} | Size: {w.width}x{w.height}")

if __name__ == "__main__":
    list_open_windows()
