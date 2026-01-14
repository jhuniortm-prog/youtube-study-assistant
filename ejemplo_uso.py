"""
Script de ejemplo para demostrar el uso del módulo backend.
Este archivo muestra cómo integrar el sistema en una aplicación.
"""

from core.orchestrator import StudyAssistantOrchestrator


def ejemplo_uso_basico():
    """Ejemplo básico de uso del sistema."""
    print("\n" + "="*70)
    print("  EJEMPLO 1: Uso Básico")
    print("="*70 + "\n")
    
    # Crear instancia del orquestador
    orchestrator = StudyAssistantOrchestrator()
    
    # URL de ejemplo (video público de YouTube)
    url = "https://www.youtube.com/watch?v=jNQXAC9IVRw"  # "Me at the zoo" - primer video de YouTube
    
    # Preparar entorno de estudio
    print(f"📺 Procesando: {url}\n")
    result = orchestrator.prepare_study_environment(url)
    
    # Mostrar resultado
    summary = orchestrator.get_summary(result)
    print(summary)
    
    return result


def ejemplo_con_ruta_personalizada():
    """Ejemplo con ruta de salida personalizada."""
    print("\n" + "="*70)
    print("  EJEMPLO 2: Ruta Personalizada")
    print("="*70 + "\n")
    
    orchestrator = StudyAssistantOrchestrator()
    
    url = "https://www.youtube.com/watch?v=jNQXAC9IVRw"
    custom_path = "./mis_estudios_personalizados"
    
    print(f"📺 Procesando: {url}")
    print(f"📁 Carpeta destino: {custom_path}\n")
    
    result = orchestrator.prepare_study_environment(
        youtube_url=url,
        base_path=custom_path
    )
    
    summary = orchestrator.get_summary(result)
    print(summary)
    
    return result


def ejemplo_manejo_errores():
    """Ejemplo de manejo de errores."""
    print("\n" + "="*70)
    print("  EJEMPLO 3: Manejo de Errores")
    print("="*70 + "\n")
    
    orchestrator = StudyAssistantOrchestrator()
    
    # URL inválida
    url_invalida = "https://www.ejemplo.com/no-es-youtube"
    
    print(f"📺 Intentando procesar URL inválida: {url_invalida}\n")
    
    result = orchestrator.prepare_study_environment(url_invalida)
    
    if not result['success']:
        print(f"❌ Error capturado correctamente: {result['error']}\n")
        print("✓ El sistema maneja errores sin crashes")
    
    return result


def ejemplo_integracion_gui():
    """Ejemplo de cómo integrar con una GUI."""
    print("\n" + "="*70)
    print("  EJEMPLO 4: Integración con GUI (Simulación)")
    print("="*70 + "\n")
    
    class SimulatedGUI:
        """Simulación de una clase GUI."""
        
        def __init__(self):
            self.orchestrator = StudyAssistantOrchestrator()
        
        def on_process_button_click(self, url_from_input):
            """Simula el evento de clic en botón 'Procesar'."""
            print(f"[GUI] Usuario ingresó URL: {url_from_input}")
            print("[GUI] Procesando...\n")
            
            result = self.orchestrator.prepare_study_environment(url_from_input)
            
            if result['success']:
                self.show_success_dialog(result)
            else:
                self.show_error_dialog(result)
            
            return result
        
        def show_success_dialog(self, result):
            """Simula un diálogo de éxito."""
            print("[GUI] ✓ DIÁLOGO DE ÉXITO")
            print(f"[GUI] Carpeta creada: {result['study_folder']}")
            print(f"[GUI] Archivo Markdown: {result['markdown_file']}")
            if result['subtitle_file']:
                print(f"[GUI] Subtítulos: {result['subtitle_file']}")
        
        def show_error_dialog(self, result):
            """Simula un diálogo de error."""
            print("[GUI] ❌ DIÁLOGO DE ERROR")
            print(f"[GUI] {result['error']}")
    
    # Simular uso de la GUI
    gui = SimulatedGUI()
    url = "https://www.youtube.com/watch?v=jNQXAC9IVRw"
    
    result = gui.on_process_button_click(url)
    
    return result


def main():
    """Ejecuta todos los ejemplos."""
    print("\n" + "█"*70)
    print("  YouTube Study Assistant - Ejemplos de Uso")
    print("█"*70)
    
    # Descomentar el ejemplo que quieras ejecutar:
    
    # ejemplo_uso_basico()
    # ejemplo_con_ruta_personalizada()
    # ejemplo_manejo_errores()
    ejemplo_integracion_gui()
    
    print("\n" + "█"*70)
    print("  Ejemplos completados")
    print("█"*70 + "\n")


if __name__ == '__main__':
    main()
