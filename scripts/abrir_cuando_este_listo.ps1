$ErrorActionPreference = "SilentlyContinue"

$urlAplicacion = "http://127.0.0.1:8001/"
$urlEstado = "http://127.0.0.1:8001/health/"
$limite = (Get-Date).AddSeconds(60)

do {
    $estadoHttp = & curl.exe --noproxy "*" --silent --output NUL `
        --write-out "%{http_code}" --connect-timeout 1 --max-time 2 $urlEstado

    if ($estadoHttp -eq "200") {
        Start-Process $urlAplicacion
        exit 0
    }

    Start-Sleep -Milliseconds 500
}
while ((Get-Date) -lt $limite)

exit 1
