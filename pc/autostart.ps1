param([Parameter(Position = 0)][ValidateSet('install', 'remove')][string]$Action = 'install')

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$startup = [Environment]::GetFolderPath('Startup')
$linkPath = Join-Path $startup 'PulseDeck.lnk'

if ($Action -eq 'remove') {
    if (Test-Path $linkPath) {
        Remove-Item $linkPath -Force
        Write-Host "已移除开机自启：$linkPath"
    } else {
        Write-Host "没有找到 PulseDeck 的开机自启项。"
    }
    exit 0
}

$startBat = Join-Path $root 'start.bat'
if (-not (Test-Path $startBat)) {
    Write-Host "[错误] 找不到 start.bat：$startBat"
    exit 1
}

$shell = New-Object -ComObject WScript.Shell
$shortcut = $shell.CreateShortcut($linkPath)
$shortcut.TargetPath = $startBat
$shortcut.WorkingDirectory = $root
$shortcut.WindowStyle = 7
$shortcut.Description = 'PulseDeck 电脑伴侣'
$shortcut.Save()
Write-Host "已加入开机自启（窗口最小化）：$linkPath"
Write-Host "取消请运行 remove_autostart.bat。"
