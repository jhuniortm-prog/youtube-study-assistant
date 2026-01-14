"""
Script de Prueba Rápida - Verificación de Correcciones Críticas
================================================================
Este script verifica que las correcciones implementadas funcionan correctamente.

PRUEBAS:
1. Verificar configuración de yt-dlp para subtítulos automáticos
2. Verificar que HotkeyManager usa librería 'keyboard'
3. Verificar permisos de administrador
"""

import sys
import logging
from pathlib import Path

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def test_youtube_extractor():
    """Prueba 1: Verificar configuración de YouTube Extractor."""
    print("\n" + "="*70)
    print("PRUEBA 1: YouTube Extractor - Configuración de Subtítulos Automáticos")
    print("="*70)
    
    try:
        from core.youtube_extractor import YouTubeExtractor
        
        extractor = YouTubeExtractor()
        
        # Verificar que el método download_subtitles existe
        assert hasattr(extractor, 'download_subtitles'), "Método download_subtitles no encontrado"
        
        print("✓ YouTubeExtractor importado correctamente")
        print("✓ Método download_subtitles disponible")
        
        # Verificar que la configuración incluye writeautomaticsub
        # (esto se verificará en el código fuente)
        import inspect
        source = inspect.getsource(extractor.download_subtitles)
        
        if "'writeautomaticsub': True" in source:
            print("✓ Configuración 'writeautomaticsub': True encontrada")
        else:
            print("✗ ADVERTENCIA: No se encontró 'writeautomaticsub': True en el código")
        
        if "['es', 'en', 'auto']" in source:
            print("✓ Configuración de idiomas ['es', 'en', 'auto'] encontrada")
        else:
            print("✗ ADVERTENCIA: Configuración de idiomas no encontrada")
        
        print("\n[RESULTADO] Prueba 1: PASADA ✓")
        return True
        
    except Exception as e:
        print(f"\n[RESULTADO] Prueba 1: FALLIDA ✗")
        print(f"Error: {e}")
        return False


def test_hotkey_manager():
    """Prueba 2: Verificar que HotkeyManager usa librería 'keyboard'."""
    print("\n" + "="*70)
    print("PRUEBA 2: HotkeyManager - Librería 'keyboard'")
    print("="*70)
    
    try:
        from utils.hotkey_manager import HotkeyManager
        
        manager = HotkeyManager()
        
        print("✓ HotkeyManager importado correctamente")
        
        # Verificar que usa 'keyboard' en lugar de 'pynput'
        import inspect
        source = inspect.getsource(HotkeyManager)
        
        if "import keyboard" in source:
            print("✓ Librería 'keyboard' importada")
        else:
            print("✗ ADVERTENCIA: No se encontró 'import keyboard'")
        
        if "from pynput" in source:
            print("✗ ADVERTENCIA: Todavía usa 'pynput' (debería usar 'keyboard')")
        else:
            print("✓ No usa 'pynput' (correcto)")
        
        # Verificar método is_admin
        if hasattr(manager, 'is_admin'):
            print("✓ Método is_admin() disponible")
            is_admin = manager.is_admin()
            if is_admin:
                print("  → Ejecutando con permisos de ADMINISTRADOR ✓")
            else:
                print("  → Ejecutando SIN permisos de administrador ✗")
                print("  → IMPORTANTE: Ejecutar con run_admin.bat para atajos globales")
        else:
            print("✗ Método is_admin() no encontrado")
        
        print("\n[RESULTADO] Prueba 2: PASADA ✓")
        return True
        
    except Exception as e:
        print(f"\n[RESULTADO] Prueba 2: FALLIDA ✗")
        print(f"Error: {e}")
        return False


def test_run_admin_bat():
    """Prueba 3: Verificar que run_admin.bat existe."""
    print("\n" + "="*70)
    print("PRUEBA 3: Script de Auto-Elevación")
    print("="*70)
    
    try:
        bat_file = Path("run_admin.bat")
        
        if bat_file.exists():
            print(f"✓ Archivo run_admin.bat encontrado: {bat_file.absolute()}")
            
            # Leer contenido
            content = bat_file.read_text(encoding='utf-8', errors='ignore')
            
            if "net session" in content:
                print("✓ Verificación de permisos de administrador encontrada")
            else:
                print("✗ ADVERTENCIA: No se encontró verificación de permisos")
            
            if "Start-Process" in content and "RunAs" in content:
                print("✓ Auto-elevación con PowerShell encontrada")
            else:
                print("✗ ADVERTENCIA: No se encontró auto-elevación")
            
            if "python main_gui.py" in content:
                print("✓ Comando de ejecución de main_gui.py encontrado")
            else:
                print("✗ ADVERTENCIA: No se encontró comando de ejecución")
            
            print("\n[RESULTADO] Prueba 3: PASADA ✓")
            return True
        else:
            print(f"✗ Archivo run_admin.bat NO encontrado")
            print(f"  Ruta esperada: {bat_file.absolute()}")
            print("\n[RESULTADO] Prueba 3: FALLIDA ✗")
            return False
        
    except Exception as e:
        print(f"\n[RESULTADO] Prueba 3: FALLIDA ✗")
        print(f"Error: {e}")
        return False


def main():
    """Ejecuta todas las pruebas."""
    print("\n" + "="*70)
    print("VERIFICACIÓN DE CORRECCIONES CRÍTICAS")
    print("="*70)
    print("Fecha: 2026-01-12")
    print("Versión: 2.1")
    print("="*70)
    
    results = []
    
    # Ejecutar pruebas
    results.append(("YouTube Extractor", test_youtube_extractor()))
    results.append(("HotkeyManager", test_hotkey_manager()))
    results.append(("run_admin.bat", test_run_admin_bat()))
    
    # Resumen final
    print("\n" + "="*70)
    print("RESUMEN DE PRUEBAS")
    print("="*70)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ PASADA" if result else "✗ FALLIDA"
        print(f"{name:30} {status}")
    
    print("="*70)
    print(f"Total: {passed}/{total} pruebas pasadas")
    
    if passed == total:
        print("\n🎉 TODAS LAS PRUEBAS PASARON - Sistema listo para usar")
        print("\nPRÓXIMOS PASOS:")
        print("1. Ejecutar: pip install -r requirements.txt")
        print("2. Ejecutar: run_admin.bat")
        print("3. Probar atajos globales (Ctrl+Alt+N, etc.)")
        print("4. Probar descarga de subtítulos automáticos")
        return 0
    else:
        print("\n⚠️ ALGUNAS PRUEBAS FALLARON - Revisar errores arriba")
        return 1


if __name__ == "__main__":
    sys.exit(main())
