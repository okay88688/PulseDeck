' PulseDeck USB auto-connect: start the local agent without a console window.
Set fso = CreateObject("Scripting.FileSystemObject")
Set shell = CreateObject("WScript.Shell")
root = fso.GetParentFolderName(fso.GetParentFolderName(WScript.ScriptFullName))
shell.CurrentDirectory = root
py = root & "\runtime\python.exe"
If fso.FileExists(py) Then
  shell.Run """" & py & """ pc\server.py", 0, False
Else
  shell.Run "python pc\server.py", 0, False
End If
