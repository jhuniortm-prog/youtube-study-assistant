"""
Punto de entrada para la interfaz gráfica Cerebro Digital.
YouTube Study Assistant - Fase 2
"""

import sys
import logging
from pathlib import Path

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('cerebro_digital.log', encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


def check_dependencies():
    """Verifica dependencias críticas antes de iniciar."""
    missing = []
    
    try:
        import customtkinter
    except ImportError:
        missing.append('customtkinter')
    
    try:
        import pytesseract
    except ImportError:
        missing.append('pytesseract')
    
    try:
        import mss
    except ImportError:
        missing.append('mss')
    
    try:
        import pynput
    except ImportError:
        missing.append('pynput')
    
    if missing:
        print("\n" + "="*70)
        print("  ❌ DEPENDENCIAS FALTANTES")
        print("="*70)
        print(f"\nLos siguientes paquetes no están instalados:")
        for pkg in missing:
            print(f"  - {pkg}")
        print("\nSolución:")
        print("  1. Ejecuta: pip install -r requirements.txt")
        print("  2. Ejecuta: python setup_dependencies.py")
        print("  3. Ejecuta: python verify_environment.py")
        print("\n" + "="*70 + "\n")
        return False
    
    return True


def main():
    """Inicia la aplicación GUI."""
    print("\n" + "█"*70)
    print("  🧠 YouTube Study Assistant - Cerebro Digital")
    print("█"*70 + "\n")
    
    # Verificar dependencias
    if not check_dependencies():
        sys.exit(1)
    
    try:
        # Importar GUI
        from gui.cerebro_digital import CerebroDigitalGUI
        
        logger.info("Iniciando Cerebro Digital...")
        
        # Crear y ejecutar aplicación
        app = CerebroDigitalGUI()
        app.mainloop()
        
        logger.info("Cerebro Digital cerrado")
        
    except KeyboardInterrupt:
        logger.info("Aplicación interrumpida por usuario")
        sys.exit(0)
        
    except Exception as e:
        logger.error(f"Error fatal en GUI: {e}", exc_info=True)
        
        print("\n" + "="*70)
        print("  ❌ ERROR FATAL")
        print("="*70)
        print(f"\n{e}\n")
        print("Verifica el archivo 'cerebro_digital.log' para más detalles.")
        print("\nSi el error es sobre Tesseract o PyAudio:")
        print("  - Ejecuta: python verify_environment.py")
        print("  - Ejecuta: python setup_dependencies.py")
        print("\n" + "="*70 + "\n")
        
        sys.exit(1)


if __name__ == '__main__':
    main()
