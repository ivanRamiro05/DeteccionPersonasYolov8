@echo off
REM Script de inicio para Windows
REM Detector de Personas - Aplicación Web

echo.
echo ============================================================
echo   Detector de Personas - Aplicacion Web
echo ============================================================
echo.

REM Verificar Python
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python no esta instalado o no esta en el PATH
    pause
    exit /b 1
)

REM Cambiar a directorio web
cd /d "%~dp0"

REM Instalar requisitos
echo Instalando dependencias...
pip install -q -r requirements.txt

echo.
echo ============================================================
echo   Iniciando Backend - Detector de Personas
echo ============================================================
echo.
echo   API Backend:  http://localhost:5000/api
echo   Interfaz:     http://localhost:5000/web/index.html
echo.
echo   Presiona Ctrl+C para salir
echo.
echo ============================================================
echo.

REM Iniciar Python backend
python app_backend.py

pause
