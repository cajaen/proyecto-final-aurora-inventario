$ErrorActionPreference = "SilentlyContinue"

$urlAplicacion = "http://127.0.0.1:8000/"
$urlEstado = "http://127.0.0.1:8000/health/"
$limite = (Get-Date).AddSeconds(60)

do {
    try {
        $respuesta = Invoke-WebRequest -UseBasicParsing -TimeoutSec 2 $urlEstado
        if ($respuesta.StatusCode -eq 200) {
            Start-Process $urlAplicacion
            exit 0
        }
    }
    catch {
        # El servidor todavia esta iniciando; se vuelve a comprobar enseguida.
    }

    Start-Sleep -Milliseconds 500
}
while ((Get-Date) -lt $limite)

exit 1
