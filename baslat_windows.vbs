Set fso = CreateObject("Scripting.FileSystemObject")
projeDizini = fso.GetParentFolderName(WScript.ScriptFullName)
Set WshShell = CreateObject("WScript.Shell")
WshShell.CurrentDirectory = projeDizini
WshShell.Run """" & projeDizini & "\venv\Scripts\pythonw.exe"" """ & projeDizini & "\app.py""", 0, False
