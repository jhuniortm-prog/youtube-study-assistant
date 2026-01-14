"""
YouTube Study Assistant - Punto de entrada principal
Interfaz CLI para preparar entornos de estudio desde URLs de YouTube.
"""

import sys
import argparse
from pathlib import Path

from core.orchestrator import StudyAssistantOrchestrator


def main():
    """
    Función principal del programa.
    Procesa argumentos de línea de comandos y ejecuta el orquestador.
    """
    # Configurar parser de argumentos
    parser = argparse.ArgumentParser(
        description='YouTube Study Assistant - Prepara entornos de estudio automaticamente',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Ejemplos de uso:
  python main.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
  python main.py "https://youtu.be/dQw4w9WgXcQ" --output ./mis_estudios
  python main.py "https://www.youtube.com/watch?v=dQw4w9WgXcQ" -o C:\\Estudios
        """
    )
    
    parser.add_argument(
        'url',
        type=str,
        help='URL del video de YouTube'
    )
    
    parser.add_argument(
        '-o', '--output',
        type=str,
        default='./estudios',
        help='Carpeta base donde crear el entorno de estudio (default: ./estudios)'
    )
    
    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Mostrar informacion detallada del proceso'
    )
    
    # Parsear argumentos
    args = parser.parse_args()
    
    # Crear orquestador
    orchestrator = StudyAssistantOrchestrator()
    
    # Mostrar banner
    print("\n" + "="*60)
    print("  YouTube Study Assistant - Backend Module")
    print("="*60 + "\n")
    
    # Ejecutar preparación
    print(f"[VIDEO] Procesando: {args.url}\n")
    
    result = orchestrator.prepare_study_environment(
        youtube_url=args.url,
        base_path=args.output
    )
    
    # Mostrar resultado
    summary = orchestrator.get_summary(result)
    print(summary)
    
    # Retornar código de salida apropiado
    if result['success']:
        print("\n" + "="*60)
        print("  [OK] Proceso completado exitosamente")
        print("="*60 + "\n")
        return 0
    else:
        print("\n" + "="*60)
        print("  [ERROR] El proceso fallo")
        print("="*60 + "\n")
        return 1


if __name__ == '__main__':
    sys.exit(main())
