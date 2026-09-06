import pyautogui
import pyperclip
import time

def launch_via_start_search(app_name: str) -> bool:
    print(f"Searching and launching '{app_name}' via Windows Search...")
    pyautogui.hotkey("win", "s")
    time.sleep(0.3)
    pyperclip.copy(app_name)
    pyautogui.hotkey("ctrl", "v")
    time.sleep(0.5)
    pyautogui.press("enter")
    return True

if __name__ == "__main__":
    print("Test script ready.")
