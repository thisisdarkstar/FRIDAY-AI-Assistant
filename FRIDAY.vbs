Set WshShell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")
rootDir = fso.GetParentFolderName(WScript.ScriptFullName)
WshShell.CurrentDirectory = rootDir

pyExe = rootDir & "\venv\Scripts\pythonw.exe"
If Not fso.FileExists(pyExe) Then
  pyExe = rootDir & "\venv\Scripts\python.exe"
End If

' Launch FRIDAY silently with no console window (tray icon handles show/hide/quit)
WshShell.Run """" & pyExe & """ """ & rootDir & "\main.py""", 0, False
