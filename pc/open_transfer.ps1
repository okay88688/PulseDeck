$ErrorActionPreference = "SilentlyContinue"
$root = Split-Path -Parent $PSScriptRoot
$base = "http://127.0.0.1:18765"
$url = "$base/transfer"

function Test-PulseDeck {
    try {
        $response = Invoke-WebRequest -UseBasicParsing -Uri "$base/api/health" -TimeoutSec 1
        return $response.StatusCode -eq 200
    } catch {
        return $false
    }
}

if (-not (Test-PulseDeck)) {
    $runtimePy = Join-Path $root "runtime\python.exe"
    if (Test-Path $runtimePy) {
        $py = $runtimePy
    } else {
        $py = "python"
    }
    Start-Process -FilePath $py -ArgumentList @("pc\server.py") -WorkingDirectory $root -WindowStyle Hidden
    for ($i = 0; $i -lt 30; $i++) {
        Start-Sleep -Milliseconds 500
        if (Test-PulseDeck) { break }
    }
}

Start-Process $url
