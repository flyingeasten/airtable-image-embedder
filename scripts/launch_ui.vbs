Option Explicit

Dim fso, shell, scriptDir, repoDir, pywPath, launcherPath, cmd

Set fso = CreateObject("Scripting.FileSystemObject")
Set shell = CreateObject("WScript.Shell")

scriptDir = fso.GetParentFolderName(WScript.ScriptFullName)
repoDir = fso.GetParentFolderName(scriptDir)
pywPath = "C:\Python314\pythonw.exe"
launcherPath = scriptDir & "\launch_ui.py"

cmd = """" & pywPath & """ """ & launcherPath & """"
shell.CurrentDirectory = repoDir
shell.Run cmd, 0, False

