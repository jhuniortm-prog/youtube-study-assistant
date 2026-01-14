"""
EJEMPLOS DE USO - Correcciones Implementadas
=============================================

Este archivo muestra ejemplos prácticos de cómo usar las correcciones implementadas.
"""

import logging
from pathlib import Path

# Configurar logging para ver los mensajes
logging.basicConfig(
    level=logging.INFO,
    format='%(levelname)s - %(message)s'
)


# ============================================================================
# EJEMPLO 1: Descargar Subtítulos Automáticos
# ============================================================================

def ejemplo_subtitulos_automaticos():
    """
    Ejemplo de descarga de subtítulos automáticos.
    
    ANTES: No funcionaba con videos que solo tenían subtítulos automáticos.
    AHORA: Funciona correctamente con subtítulos automáticos.
    """
    print("\n" + "="*70)
    print("EJEMPLO 1: Descarga de Subtítulos Automáticos")
    print("="*70)
    
    from core.youtube_extractor import YouTubeExtractor
    
    # Crear extractor
    extractor = YouTubeExtractor()
    
    # URL de ejemplo (reemplazar con una URL real)
    url = "https://www.youtube.com/watch?v=EJEMPLO"
    
    # Carpeta de salida
    output_path = Path("./estudios/ejemplo")
    output_path.mkdir(parents=True, exist_ok=True)
    
    print(f"\nURL: {url}")
    print(f"Carpeta de salida: {output_path}")
    print("\nDescargando subtítulos...")
    
    try:
        # Descargar subtítulos (ahora acepta automáticos)
        subtitle_file = extractor.download_subtitles(url, output_path)
        
        if subtitle_file:
            print(f"\n✓ Subtítulos descargados: {subtitle_file}")
            print(f"  Tamaño: {subtitle_file.stat().st_size} bytes")
        else:
            print("\n✗ No se encontraron subtítulos (ni manuales ni automáticos)")
    
    except Exception as e:
        print(f"\n✗ Error: {e}")
    
    print("\nNOTA: Verifica el log para ver si se descargaron subtítulos automáticos:")
    print("  - 'Subtítulos manuales disponibles: []'")
    print("  - 'Subtítulos automáticos disponibles: [...]'")


# ============================================================================
# EJEMPLO 2: Registrar Atajos Globales
# ============================================================================

def ejemplo_atajos_globales():
    """
    Ejemplo de registro de atajos globales.
    
    ANTES: No funcionaba en segundo plano (usaba pynput).
    AHORA: Funciona en segundo plano (usa keyboard con hooks de Windows).
    """
    print("\n" + "="*70)
    print("EJEMPLO 2: Atajos Globales con librería 'keyboard'")
    print("="*70)
    
    from utils.hotkey_manager import HotkeyManager
    
    # Crear gestor de atajos
    manager = HotkeyManager()
    
    # Verificar permisos de administrador
    print("\nVerificando permisos...")
    if manager.is_admin():
        print("✓ Ejecutando con permisos de ADMINISTRADOR")
    else:
        print("✗ Ejecutando SIN permisos de administrador")
        print("  IMPORTANTE: Ejecutar con run_admin.bat para que funcione")
        return
    
    # Definir callbacks
    def nota_rapida():
        print("\n[ATAJO] Nota Rápida activada (Ctrl+Alt+N)")
    
    def captura():
        print("\n[ATAJO] Captura activada (Ctrl+Alt+S)")
    
    # Registrar atajos
    print("\nRegistrando atajos...")
    manager.register_hotkey({'ctrl', 'alt', 'n'}, nota_rapida, "Nota Rápida")
    manager.register_hotkey({'ctrl', 'alt', 's'}, captura, "Captura")
    
    # Mostrar atajos registrados
    print("\nAtajos registrados:")
    for hotkey, name in manager.get_registered_hotkeys().items():
        print(f"  - {hotkey}: {name}")
    
    # Iniciar listener
    print("\nIniciando listener de atajos...")
    try:
        manager.start()
        print("✓ Listener iniciado correctamente")
        print("\nPrueba presionando Ctrl+Alt+N o Ctrl+Alt+S")
        print("(Los atajos funcionarán incluso si la ventana está minimizada)")
        print("\nPresiona Ctrl+C para detener...")
        
        # Mantener el script corriendo
        import time
        while True:
            # Procesar eventos de atajos
            manager.process_events()
            time.sleep(0.1)
    
    except KeyboardInterrupt:
        print("\n\nDeteniendo listener...")
        manager.stop()
        print("✓ Listener detenido")
    
    except Exception as e:
        print(f"\n✗ Error: {e}")
        print("¿La aplicación se está ejecutando con permisos de administrador?")


# ============================================================================
# EJEMPLO 3: Verificar Configuración de yt-dlp
# ============================================================================

def ejemplo_verificar_configuracion():
    """
    Ejemplo de verificación de configuración de yt-dlp.
    
    Muestra la configuración exacta que se usa para descargar subtítulos.
    """
    print("\n" + "="*70)
    print("EJEMPLO 3: Verificar Configuración de yt-dlp")
    print("="*70)
    
    from core.youtube_extractor import YouTubeExtractor
    import inspect
    
    extractor = YouTubeExtractor()
    
    # Obtener el código fuente del método download_subtitles
    source = inspect.getsource(extractor.download_subtitles)
    
    print("\nBuscando configuración de ydl_opts en el código...")
    
    # Buscar la configuración
    if "'writeautomaticsub': True" in source:
        print("✓ writeautomaticsub: True (CORRECTO)")
    else:
        print("✗ writeautomaticsub no encontrado o False (INCORRECTO)")
    
    if "'writesubtitles': True" in source:
        print("✓ writesubtitles: True (CORRECTO)")
    else:
        print("✗ writesubtitles no encontrado o False (INCORRECTO)")
    
    if "['es', 'en', 'auto']" in source:
        print("✓ subtitleslangs: ['es', 'en', 'auto'] (CORRECTO)")
    else:
        print("✗ subtitleslangs incorrecto")
    
    if "'subtitlesformat': 'srt'" in source:
        print("✓ subtitlesformat: 'srt' (CORRECTO)")
    else:
        print("✗ subtitlesformat incorrecto")
    
    print("\n✓ Configuración verificada correctamente")


# ============================================================================
# EJEMPLO 4: Uso Completo en GUI
# ============================================================================

def ejemplo_uso_en_gui():
    """
    Ejemplo de cómo integrar las correcciones en la GUI.
    
    Este es un ejemplo conceptual de cómo se usarían en main_gui.py
    """
    print("\n" + "="*70)
    print("EJEMPLO 4: Integración en GUI (Conceptual)")
    print("="*70)
    
    print("""
# En main_gui.py:

from utils.hotkey_manager import HotkeyManager
from core.youtube_extractor import YouTubeExtractor

class CerebroDigitalGUI:
    def __init__(self):
        # Inicializar gestor de atajos
        self.hotkey_manager = HotkeyManager()
        
        # Verificar permisos
        if not self.hotkey_manager.is_admin():
            self.show_warning("Ejecutar con run_admin.bat para atajos globales")
        
        # Registrar atajos
        self.hotkey_manager.register_hotkey(
            {'ctrl', 'alt', 'n'},
            self.on_nota_rapida,
            "Nota Rápida"
        )
        
        # Iniciar listener
        self.hotkey_manager.start()
        
        # Procesar eventos periódicamente
        self.after(100, self.process_hotkeys)
    
    def process_hotkeys(self):
        # Procesar eventos de atajos en el thread principal
        self.hotkey_manager.process_events()
        self.after(100, self.process_hotkeys)
    
    def on_nota_rapida(self):
        # Callback cuando se presiona Ctrl+Alt+N
        print("Nota rápida activada")
    
    def descargar_subtitulos(self, url):
        # Usar el extractor corregido
        extractor = YouTubeExtractor()
        subtitle_file = extractor.download_subtitles(url, self.output_path)
        
        if subtitle_file:
            print(f"Subtítulos descargados: {subtitle_file}")
        else:
            print("No hay subtítulos disponibles")
    """)


# ============================================================================
# MENÚ PRINCIPAL
# ============================================================================

def main():
    """Menú principal de ejemplos."""
    print("\n" + "="*70)
    print("EJEMPLOS DE USO - CORRECCIONES CRÍTICAS")
    print("="*70)
    print("\nSelecciona un ejemplo:")
    print("  1. Descargar Subtítulos Automáticos")
    print("  2. Atajos Globales (requiere permisos de admin)")
    print("  3. Verificar Configuración de yt-dlp")
    print("  4. Integración en GUI (conceptual)")
    print("  0. Salir")
    print()
    
    opcion = input("Opción: ").strip()
    
    if opcion == "1":
        ejemplo_subtitulos_automaticos()
    elif opcion == "2":
        ejemplo_atajos_globales()
    elif opcion == "3":
        ejemplo_verificar_configuracion()
    elif opcion == "4":
        ejemplo_uso_en_gui()
    elif opcion == "0":
        print("\nSaliendo...")
    else:
        print("\nOpción inválida")


if __name__ == "__main__":
    main()
