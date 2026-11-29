@echo off
setlocal
cd /d "%~dp0"
title Mercadex - Control de mercancia
color 0F

echo ==============================================
echo        MERCADEX - CONTROL DE MERCANCIA
echo ==============================================
echo.

set "FIRST_RUN=0"
if not exist "db.sqlite3" set "FIRST_RUN=1"

if not exist ".venv\Scripts\python.exe" (
    echo [1/4] Preparando el entorno por primera vez...
    py -m venv .venv
    if errorlevel 1 goto :error
    ".venv\Scripts\python.exe" -m pip install -r requirements.txt
    if errorlevel 1 goto :error
) else (
    echo [1/4] Entorno listo.
)

echo [2/4] Actualizando la base de datos...
".venv\Scripts\python.exe" manage.py migrate --noinput --no-color
if errorlevel 1 goto :error

if "%FIRST_RUN%"=="1" (
    echo [3/4] Creando datos de demostracion...
    ".venv\Scripts\python.exe" manage.py seed_demo --no-color
    if errorlevel 1 goto :error
) else (
    echo [3/4] Datos existentes conservados.
)

echo [4/4] Iniciando Mercadex en http://127.0.0.1:8000/
echo.
echo Para detener Mercadex, cierre esta ventana o presione Ctrl+C.

rem Si Mercadex ya esta funcionando, no intenta iniciar una segunda copia.
powershell -NoProfile -Command "try { $respuesta = Invoke-WebRequest -UseBasicParsing -TimeoutSec 2 'http://127.0.0.1:8000/health/'; if ($respuesta.StatusCode -eq 200) { exit 0 } } catch {}; exit 1"
if not errorlevel 1 (
    echo Mercadex ya estaba en ejecucion.
    if not defined MERCADEX_NO_BROWSER start "" "http://127.0.0.1:8000/"
    goto :end
)

rem El navegador se abre solamente cuando el servidor responde de verdad.
if not defined MERCADEX_NO_BROWSER start "" powershell -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "%~dp0scripts\abrir_cuando_este_listo.ps1"

set "PYTHONUNBUFFERED=1"
".venv\Scripts\python.exe" -u manage.py runserver 127.0.0.1:8000 --noreload --no-color
if errorlevel 1 goto :server_error
goto :end

:server_error
echo.
echo El servidor se detuvo antes de completar el inicio.
echo Verifique que ninguna otra aplicacion este usando el puerto 8000.
pause
goto :end

:error
echo.
echo No fue posible iniciar Mercadex. Revise el mensaje anterior.
pause

:end
endlocal
