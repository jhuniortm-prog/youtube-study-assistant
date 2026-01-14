@echo off
REM ============================================================================
REM Verificación Rápida de Correcciones
REM ============================================================================
REM Este script verifica que todas las correcciones estén implementadas
REM ============================================================================

title Verificacion de Correcciones

echo.
echo ============================================================================
echo   VERIFICACION RAPIDA DE CORRECCIONES CRITICAS
echo ============================================================================
echo.

REM Cambiar al directorio del script
cd /d "%~dp0"

echo [*] Directorio: %CD%
echo.

REM Verificar Python
python --version >nul 2>&1
if %errorLevel% neq 0 (
    echo [ERROR] Python no encontrado
    pause
    exit /b 1
)

echo [OK] Python instalado
python --version
echo.

REM Ejecutar script de pruebas
echo [*] Ejecutando pruebas automatizadas...
echo.

python test_correcciones.py

if %errorLevel% neq 0 (
    echo.
    echo [ERROR] Algunas pruebas fallaron
    echo [*] Revisa el output arriba para mas detalles
    pause
    exit /b 1
)

echo.
echo ============================================================================
echo   VERIFICACION COMPLETADA EXITOSAMENTE
echo ============================================================================
echo.
echo Proximos pasos:
echo   1. Ejecutar: pip install -r requirements.txt
echo   2. Ejecutar: run_admin.bat
echo   3. Probar atajos globales (Ctrl+Alt+N, S, M, V)
echo   4. Probar descarga de subtitulos automaticos
echo.
echo Para mas informacion, consulta: LEEME_PRIMERO.md
echo.

pause
exit /b 0
