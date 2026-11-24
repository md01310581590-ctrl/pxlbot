Set WshShell = CreateObject("WScript.Shell")
strPath = CreateObject("Scripting.FileSystemObject").GetParentFolderName(WScript.ScriptFullName)
WshShell.CurrentDirectory = strPath
WshShell.Run "cmd /c start_bot_loop.bat", 0, False
MsgBox "PxlBot Studios Bot started in background mode (24/7 auto-restart enabled)!", 64, "PxlBot Studios"
