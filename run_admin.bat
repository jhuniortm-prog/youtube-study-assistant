@echo off
REM ============================================================================
REM Script de Auto-Elevación para Cerebro Digital
REM ============================================================================
REM Este script verifica si tiene permisos de administrador.
REM Si NO los tiene, se solicita a sí mismo con permisos elevados (RunAs).
REM Luego ejecuta main_gui.py con Python.
REM ============================================================================

title Cerebro Digital - Launcher

REM Verificar permisos de administrador
net session >nul 2>&1
if %errorLevel% == 0 (
    echo [OK] Ejecutando con permisos de administrador
    goto :run_app
) else (
    echo [!] No se detectaron permisos de administrador
    echo [*] Solicitando elevacion de permisos...
    goto :elevate
)

:elevate
REM Solicitar permisos de administrador y re-ejecutar este script
powershell -Command "Start-Process '%~f0' -Verb RunAs"
exit /b

:run_app
REM Cambiar al directorio del script
cd /d "%~dp0"

echo.
echo ============================================================================
echo   CEREBRO DIGITAL - YouTube Study Assistant
echo ============================================================================
echo.
echo [*] Directorio de trabajo: %CD%
echo [*] Verificando entorno Python...
echo.

REM Verificar que Python está instalado
python --version >nul 2>&1
if %errorLevel% neq 0 (
    echo [ERROR] Python no encontrado en el PATH
    echo [*] Por favor instala Python 3.8+ desde https://www.python.org/
    pause
    exit /b 1
)

REM Mostrar versión de Python
python --version

echo.
echo [*] Iniciando aplicacion...
echo.

REM Ejecutar main_gui.py
python main_gui.py

REM Capturar código de salida
if %errorLevel% neq 0 (
    echo.
    echo [ERROR] La aplicacion termino con errores (codigo: %errorLevel%)
    echo [*] Revisa el archivo cerebro_digital.log para mas detalles
    pause
    exit /b %errorLevel%
)

echo.
echo [*] Aplicacion cerrada correctamente
pause
exit /b 0
