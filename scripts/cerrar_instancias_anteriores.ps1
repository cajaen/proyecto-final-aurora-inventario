$ErrorActionPreference = "Stop"

$listeners = & "$env:SystemRoot\System32\netstat.exe" -ano -p TCP |
    Select-String '^\s*TCP\s+127\.0\.0\.1:8001\s+\S+\s+LISTENING\s+(\d+)\s*$'

$processIds = foreach ($listener in $listeners) {
    [int]$listener.Matches[0].Groups[1].Value
}

foreach ($processId in ($processIds | Select-Object -Unique)) {
    $process = Get-Process -Id $processId -ErrorAction SilentlyContinue
    if ($process -and $process.ProcessName -like "python*") {
        Stop-Process -Id $processId -Force
    } elseif ($process) {
        throw "El puerto 8001 está ocupado por $($process.ProcessName). Cierre esa aplicación antes de iniciar Mercadex."
    }
}

if ($processIds) {
    Start-Sleep -Seconds 2
}
