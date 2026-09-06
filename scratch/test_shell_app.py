import win32com.client

try:
    shell = win32com.client.Dispatch("Shell.Application")
    windows = shell.Windows()
    print(f"Total Shell Windows open: {windows.Count}")
    for i in range(windows.Count):
        w = windows.Item(i)
        print(f" - [{w.LocationName}] URL: {w.LocationURL}")
except Exception as e:
    print(f"Error: {e}")
