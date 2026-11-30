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

echo [4/4] Iniciando Mercadex en http://127.0.0.1:8001/
echo.
echo Para detener Mercadex, cierre esta ventana o presione Ctrl+C.

rem El navegador se abre solamente cuando el servidor responde de verdad.
if not defined MERCADEX_NO_BROWSER start "" powershell -NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "%~dp0scripts\abrir_cuando_este_listo.ps1"

set "PYTHONUNBUFFERED=1"
rem En Windows con Python 3.14 el servidor multihilo puede aceptar la
rem conexion sin responder. El modo de un solo hilo evita ese bloqueo.
".venv\Scripts\python.exe" -u manage.py runserver 127.0.0.1:8001 --noreload --nothreading --no-color
if errorlevel 1 goto :server_error
goto :end

:server_error
echo.
echo El servidor se detuvo antes de completar el inicio.
echo Verifique que ninguna otra aplicacion este usando el puerto 8001.
pause
goto :end

:error
echo.
echo No fue posible iniciar Mercadex. Revise el mensaje anterior.
pause

:end
endlocal
