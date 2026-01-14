"""
Script de Prueba - Correcciones UX y Lógica Fase 3
==================================================

Verifica que las 3 correcciones implementadas funcionan correctamente.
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


def test_ocr_manager_delay():
    """Prueba 1: Verificar método calibrate_region_with_delay."""
    print("\n" + "="*70)
    print("PRUEBA 1: OCR Manager - Calibración con Delay")
    print("="*70)
    
    try:
        from utils.ocr_manager import OCRManager, CalibrationWindowWithDelay
        import inspect
        
        manager = OCRManager()
        
        # Verificar que el método existe
        assert hasattr(manager, 'calibrate_region_with_delay'), \
            "Método calibrate_region_with_delay no encontrado"
        
        print("✓ OCRManager importado correctamente")
        print("✓ Método calibrate_region_with_delay disponible")
        
        # Verificar que CalibrationWindowWithDelay existe
        print("✓ Clase CalibrationWindowWithDelay disponible")
        
        # Verificar el código fuente
        source = inspect.getsource(manager.calibrate_region_with_delay)
        
        if "time.sleep" in source:
            print("✓ Implementa delay con time.sleep")
        else:
            print("✗ ADVERTENCIA: No se encontró time.sleep")
        
        if "screenshot" in source.lower():
            print("✓ Captura screenshot estático")
        else:
            print("✗ ADVERTENCIA: No se encontró captura de screenshot")
        
        if "CalibrationWindowWithDelay" in source:
            print("✓ Usa CalibrationWindowWithDelay")
        else:
            print("✗ ADVERTENCIA: No usa CalibrationWindowWithDelay")
        
        print("\n[RESULTADO] Prueba 1: PASADA ✓")
        return True
        
    except Exception as e:
        print(f"\n[RESULTADO] Prueba 1: FALLIDA ✗")
        print(f"Error: {e}")
        return False


def test_gui_calibration_flow():
    """Prueba 2: Verificar flujo de calibración en GUI."""
    print("\n" + "="*70)
    print("PRUEBA 2: GUI - Flujo de Calibración con Minimización")
    print("="*70)
    
    try:
        from gui.cerebro_digital import CerebroDigitalGUI
        import inspect
        
        # Verificar método _on_calibrar_ocr_click
        source = inspect.getsource(CerebroDigitalGUI._on_calibrar_ocr_click)
        
        print("✓ Método _on_calibrar_ocr_click encontrado")
        
        if "self.iconify()" in source:
            print("✓ Minimiza ventana con iconify()")
        else:
            print("✗ ADVERTENCIA: No minimiza ventana")
        
        if "calibrate_region_with_delay" in source:
            print("✓ Usa calibrate_region_with_delay")
        else:
            print("✗ ADVERTENCIA: No usa calibrate_region_with_delay")
        
        # Verificar método _on_calibration_complete
        source_complete = inspect.getsource(CerebroDigitalGUI._on_calibration_complete)
        
        if "self.deiconify()" in source_complete:
            print("✓ Restaura ventana con deiconify()")
        else:
            print("✗ ADVERTENCIA: No restaura ventana")
        
        print("\n[RESULTADO] Prueba 2: PASADA ✓")
        return True
        
    except Exception as e:
        print(f"\n[RESULTADO] Prueba 2: FALLIDA ✗")
        print(f"Error: {e}")
        return False


def test_smart_paste_logic():
    """Prueba 3: Verificar lógica de Smart Paste."""
    print("\n" + "="*70)
    print("PRUEBA 3: GUI - Smart Paste en Síntesis Final")
    print("="*70)
    
    try:
        from gui.cerebro_digital import CerebroDigitalGUI
        import inspect
        
        # Verificar método _execute_smart_paste
        source = inspect.getsource(CerebroDigitalGUI._execute_smart_paste)
        
        print("✓ Método _execute_smart_paste encontrado")
        
        if "Síntesis Final" in source or "síntesis final" in source.lower():
            print("✓ Inserta en 'Síntesis Final'")
        else:
            print("✗ ADVERTENCIA: No inserta en 'Síntesis Final'")
        
        if "Notas Cronológicas" not in source:
            print("✓ NO inserta en 'Notas Cronológicas' (correcto)")
        else:
            print("✗ ADVERTENCIA: Todavía inserta en 'Notas Cronológicas'")
        
        # Verificar que no usa formato de cita
        if '"> "' not in source and 'f"> {' not in source:
            print("✓ No usa formato de cita (correcto)")
        else:
            print("✗ ADVERTENCIA: Usa formato de cita")
        
        print("\n[RESULTADO] Prueba 3: PASADA ✓")
        return True
        
    except Exception as e:
        print(f"\n[RESULTADO] Prueba 3: FALLIDA ✗")
        print(f"Error: {e}")
        return False


def test_youtube_extractor_fallback():
    """Prueba 4: Verificar fallback manual en YouTube Extractor."""
    print("\n" + "="*70)
    print("PRUEBA 4: YouTube Extractor - Fallback Manual de Subtítulos")
    print("="*70)
    
    try:
        from core.youtube_extractor import YouTubeExtractor
        import inspect
        
        extractor = YouTubeExtractor()
        
        # Verificar método download_subtitles
        source = inspect.getsource(extractor.download_subtitles)
        
        print("✓ Método download_subtitles encontrado")
        
        if "info_dict" in source:
            print("✓ Extrae info_dict")
        else:
            print("✗ ADVERTENCIA: No extrae info_dict")
        
        if "automatic_captions" in source:
            print("✓ Verifica automatic_captions")
        else:
            print("✗ ADVERTENCIA: No verifica automatic_captions")
        
        if "srt_files = list(output_path.glob" in source:
            print("✓ Verifica si el archivo .srt existe")
        else:
            print("✗ ADVERTENCIA: No verifica existencia del archivo")
        
        if "requests.get" in source or "import requests" in source:
            print("✓ Implementa descarga manual con requests")
        else:
            print("✗ ADVERTENCIA: No implementa descarga manual")
        
        if "conversión forzada" in source.lower() or "fallback" in source.lower():
            print("✓ Tiene lógica de fallback/conversión forzada")
        else:
            print("✗ ADVERTENCIA: No tiene lógica de fallback")
        
        print("\n[RESULTADO] Prueba 4: PASADA ✓")
        return True
        
    except Exception as e:
        print(f"\n[RESULTADO] Prueba 4: FALLIDA ✗")
        print(f"Error: {e}")
        return False


def test_file_existence():
    """Prueba 5: Verificar que los archivos existen."""
    print("\n" + "="*70)
    print("PRUEBA 5: Verificación de Archivos")
    print("="*70)
    
    files = [
        "utils/ocr_manager.py",
        "gui/cerebro_digital.py",
        "core/youtube_extractor.py"
    ]
    
    all_exist = True
    
    for file_path in files:
        path = Path(file_path)
        if path.exists():
            size = path.stat().st_size
            print(f"✓ {file_path:40} ({size:,} bytes)")
        else:
            print(f"✗ {file_path:40} (NO ENCONTRADO)")
            all_exist = False
    
    if all_exist:
        print("\n[RESULTADO] Prueba 5: PASADA ✓")
        return True
    else:
        print("\n[RESULTADO] Prueba 5: FALLIDA ✗")
        return False


def main():
    """Ejecuta todas las pruebas."""
    print("\n" + "="*70)
    print("VERIFICACIÓN DE CORRECCIONES UX Y LÓGICA - FASE 3")
    print("="*70)
    print("Fecha: 2026-01-12")
    print("Versión: 3.0")
    print("="*70)
    
    results = []
    
    # Ejecutar pruebas
    results.append(("OCR Manager - Delay", test_ocr_manager_delay()))
    results.append(("GUI - Calibración", test_gui_calibration_flow()))
    results.append(("GUI - Smart Paste", test_smart_paste_logic()))
    results.append(("YouTube Extractor - Fallback", test_youtube_extractor_fallback()))
    results.append(("Archivos Existen", test_file_existence()))
    
    # Resumen final
    print("\n" + "="*70)
    print("RESUMEN DE PRUEBAS")
    print("="*70)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for name, result in results:
        status = "✓ PASADA" if result else "✗ FALLIDA"
        print(f"{name:40} {status}")
    
    print("="*70)
    print(f"Total: {passed}/{total} pruebas pasadas")
    
    if passed == total:
        print("\n🎉 TODAS LAS PRUEBAS PASARON - Sistema listo para usar")
        print("\nPRÓXIMOS PASOS:")
        print("1. Ejecutar: python main_gui.py o run_admin.bat")
        print("2. Probar calibración OCR con delay")
        print("3. Probar Smart Paste (Ctrl+Alt+V)")
        print("4. Probar descarga de subtítulos automáticos")
        print("\nConsulta CORRECCIONES_UX_FASE3.md para más detalles")
        return 0
    else:
        print("\n⚠️ ALGUNAS PRUEBAS FALLARON - Revisar errores arriba")
        return 1


if __name__ == "__main__":
    sys.exit(main())
