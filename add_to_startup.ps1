# PowerShell script to add Internet Speed Meter to Windows Startup

$PythonPath = "C:\Users\samui\OneDrive\Desktop\InterNet Speed Meter\.venv\Scripts\pythonw.exe"
$ScriptPath = "C:\Users\samui\OneDrive\Desktop\InterNet Speed Meter\internetSpeedMeterGUI.py"
$StartupFolder = [System.Environment]::GetFolderPath('Startup')
$ShortcutPath = Join-Path $StartupFolder "Internet Speed Meter.lnk"

Write-Host "Creating startup shortcut..." -ForegroundColor Cyan

# Create shortcut
$WshShell = New-Object -ComObject WScript.Shell
$Shortcut = $WshShell.CreateShortcut($ShortcutPath)
$Shortcut.TargetPath = $PythonPath
$Shortcut.Arguments = "`"$ScriptPath`""
$Shortcut.WorkingDirectory = "C:\Users\samui\OneDrive\Desktop\InterNet Speed Meter"
$Shortcut.Description = "Internet Speed Meter - GUI Auto Start"
$Shortcut.WindowStyle = 1  # Normal window
$Shortcut.Save()

Write-Host ""
Write-Host "SUCCESS!" -ForegroundColor Green
Write-Host "Internet Speed Meter has been added to Windows Startup" -ForegroundColor Green
Write-Host ""
Write-Host "Startup folder location:" -ForegroundColor Yellow
Write-Host $StartupFolder
Write-Host ""
Write-Host "The speed meter will automatically start when you log in to Windows." -ForegroundColor Cyan
Write-Host "It will run minimized in the background." -ForegroundColor Cyan
Write-Host ""
Write-Host "To remove from startup, delete the shortcut from:" -ForegroundColor Magenta
Write-Host $ShortcutPath
Write-Host ""
