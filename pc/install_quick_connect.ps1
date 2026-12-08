$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$startup = [Environment]::GetFolderPath("Startup")
$wscript = Join-Path $env:SystemRoot "System32\wscript.exe"
$vbs = Join-Path $root "pc\start_hidden.vbs"
$linkPath = Join-Path $startup "PulseDeck USB.lnk"

if (-not (Test-Path $vbs)) {
    Write-Host "[ERROR] Missing: $vbs"
    exit 1
}

# Remove the old minimized-startup shortcut if it exists, to avoid a second agent.
$old = Join-Path $startup "PulseDeck.lnk"
if (Test-Path $old) {
    Remove-Item $old -Force -ErrorAction SilentlyContinue
}

$shell = New-Object -ComObject WScript.Shell
$shortcut = $shell.CreateShortcut($linkPath)
$shortcut.TargetPath = $wscript
$shortcut.Arguments = '"' + $vbs + '"'
$shortcut.WorkingDirectory = $root
$shortcut.WindowStyle = 7
$shortcut.Description = "PulseDeck USB auto-connect"
$shortcut.IconLocation = "$env:SystemRoot\System32\SHELL32.dll,13"
$shortcut.Save()
Write-Host "Created: $linkPath"
