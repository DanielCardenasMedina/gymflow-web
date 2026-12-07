@echo off
setlocal
cd /d "%~dp0"
title Churn IA - Evidencia 4

echo ============================================
echo          CHURN IA - EVIDENCIA 4
echo ============================================
echo.

where py >nul 2>nul
if %errorlevel%==0 (
    set "PY=py"
) else (
    where python >nul 2>nul
    if errorlevel 1 (
        echo ERROR: No se encontro Python.
        echo Instala Python 3.11 o superior y vuelve a ejecutar este archivo.
        pause
        exit /b 1
    )
    set "PY=python"
)

if not exist ".venv\Scripts\python.exe" (
    echo [1/3] Creando entorno virtual...
    %PY% -m venv .venv
    if errorlevel 1 goto error
)

echo [2/3] Instalando o verificando dependencias...
".venv\Scripts\python.exe" -m pip install --upgrade pip
if errorlevel 1 goto error
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto error

echo [3/3] Preparando datos, entrenando y verificando el modelo...
".venv\Scripts\python.exe" preparar_datos.py
if errorlevel 1 goto error
".venv\Scripts\python.exe" inspeccionar.py
if errorlevel 1 goto error
".venv\Scripts\python.exe" entrenar_modelos.py
if errorlevel 1 goto error
".venv\Scripts\python.exe" probar_modelo.py
if errorlevel 1 goto error

echo.
echo Abriendo Churn IA en http://127.0.0.1:5000
start "" http://127.0.0.1:5000
".venv\Scripts\python.exe" app.py
if errorlevel 1 goto error
goto end

:error
echo.
echo HUBO UN ERROR. Lee el mensaje anterior y toma una captura.
pause
exit /b 1

:end
pause
