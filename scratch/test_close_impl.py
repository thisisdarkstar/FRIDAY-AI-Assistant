import win32com.client
import pygetwindow as gw
import psutil

def test_explorer_close():
    print("Testing Shell.Application close for File Explorer...")
    try:
        shell = win32com.client.Dispatch("Shell.Application")
        windows = shell.Windows()
        print(f"Open explorer windows: {windows.Count}")
        for i in range(windows.Count - 1, -1, -1):
            w = windows.Item(i)
            print(f"Closing: {w.LocationName}")
            w.Quit()
        print("Done closing explorer windows.")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    test_explorer_close()
