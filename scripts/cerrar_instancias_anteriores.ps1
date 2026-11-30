$ErrorActionPreference = "Stop"

$instances = Get-CimInstance Win32_Process | Where-Object {
    $_.Name -eq "python.exe" -and
    $_.CommandLine -like "*manage.py runserver 127.0.0.1:8001*"
}

if ($instances) {
    Stop-Process -Id $instances.ProcessId -Force
    Start-Sleep -Seconds 2
}
