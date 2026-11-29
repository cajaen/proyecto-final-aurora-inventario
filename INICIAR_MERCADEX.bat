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

echo [4/4] Abriendo http://127.0.0.1:8000/
echo.
echo Para detener Mercadex, cierre esta ventana o presione Ctrl+C.
if not defined MERCADEX_NO_BROWSER start "" powershell -NoProfile -WindowStyle Hidden -Command "Start-Sleep -Seconds 2; Start-Process 'http://127.0.0.1:8000/'"
".venv\Scripts\python.exe" manage.py runserver 127.0.0.1:8000 --noreload --no-color
goto :end

:error
echo.
echo No fue posible iniciar Mercadex. Revise el mensaje anterior.
pause

:end
endlocal
