import ctypes
from ctypes import wintypes
import psutil

WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

user32 = ctypes.windll.user32

def get_window_title(hwnd):
    length = user32.GetWindowTextLengthW(hwnd)
    if length > 0:
        buff = ctypes.create_unicode_buffer(length + 1)
        user32.GetWindowTextW(hwnd, buff, length + 1)
        return buff.value
    return ""

def get_window_pid(hwnd):
    pid = wintypes.DWORD()
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    return pid.value

windows = []

def enum_windows_callback(hwnd, lparam):
    if user32.IsWindowVisible(hwnd):
        title = get_window_title(hwnd)
        if title:
            pid = get_window_pid(hwnd)
            try:
                proc = psutil.Process(pid)
                pname = proc.name()
            except Exception:
                pname = "unknown"
            windows.append({"hwnd": hwnd, "title": title, "pid": pid, "proc": pname})
    return True

cb = WNDENUMPROC(enum_windows_callback)
user32.EnumWindows(cb, 0)

print(f"Total visible windows: {len(windows)}\n")
for w in windows:
    print(f"HWND: {w['hwnd']:<8} | Proc: {w['proc']:<20} | Title: '{w['title']}'")
