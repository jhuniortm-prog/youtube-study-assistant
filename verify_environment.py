"""
Script de diagnóstico para verificar el entorno de desarrollo.
Verifica todas las dependencias necesarias para la GUI Cerebro Digital.
"""

import sys
import os
import platform
import subprocess
from pathlib import Path


class EnvironmentVerifier:
    """Verifica el estado del entorno de desarrollo."""
    
    def __init__(self):
        self.results = {
            'python': False,
            'tesseract': False,
            'pyaudio': False,
            'microphone': False,
            'packages': {}
        }
        self.errors = []
        self.warnings = []
    
    def print_header(self, text):
        """Imprime encabezado."""
        print("\n" + "="*70)
        print(f"  {text}")
        print("="*70)
    
    def verify_python(self):
        """Verifica versión de Python."""
        self.print_header("Python")
        
        version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
        print(f"Versión: {version}")
        print(f"Ejecutable: {sys.executable}")
        print(f"Plataforma: {platform.system()} {platform.release()}")
        
        if sys.version_info >= (3, 8):
            print("✓ Versión compatible")
            self.results['python'] = True
        else:
            print("✗ Se requiere Python 3.8 o superior")
            self.errors.append("Python version < 3.8")
    
    def verify_tesseract(self):
        """Verifica Tesseract OCR."""
        self.print_header("Tesseract OCR")
        
        common_paths = [
            r"C:\Program Files\Tesseract-OCR\tesseract.exe",
            r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
            r"C:\Tesseract-OCR\tesseract.exe"
        ]
        
        found = False
        for path in common_paths:
            if os.path.exists(path):
                print(f"✓ Encontrado: {path}")
                
                try:
                    result = subprocess.run(
                        [path, "--version"],
                        capture_output=True,
                        text=True,
                        timeout=5
                    )
                    version = result.stdout.split('\n')[0]
                    print(f"  Versión: {version}")
                    found = True
                    self.results['tesseract'] = True
                    break
                except Exception as e:
                    print(f"  ⚠ Error al verificar versión: {e}")
                    self.warnings.append(f"Tesseract found but version check failed: {e}")
        
        if not found:
            print("✗ Tesseract no encontrado")
            print("\nSolución:")
            print("  Ejecuta: python setup_dependencies.py")
            self.errors.append("Tesseract OCR not installed")
    
    def verify_pyaudio(self):
        """Verifica PyAudio."""
        self.print_header("PyAudio")
        
        try:
            import pyaudio
            print(f"✓ PyAudio instalado: {pyaudio.__version__}")
            
            # Intentar inicializar
            try:
                p = pyaudio.PyAudio()
                device_count = p.get_device_count()
                print(f"✓ Dispositivos de audio: {device_count}")
                
                # Listar dispositivos de entrada
                input_devices = []
                for i in range(device_count):
                    info = p.get_device_info_by_index(i)
                    if info['maxInputChannels'] > 0:
                        input_devices.append(info['name'])
                
                if input_devices:
                    print(f"✓ Micrófonos detectados: {len(input_devices)}")
                    for idx, name in enumerate(input_devices[:3], 1):
                        print(f"  {idx}. {name}")
                    if len(input_devices) > 3:
                        print(f"  ... y {len(input_devices) - 3} más")
                    self.results['microphone'] = True
                else:
                    print("⚠ No se detectaron micrófonos")
                    self.warnings.append("No microphone detected")
                
                p.terminate()
                self.results['pyaudio'] = True
                
            except Exception as e:
                print(f"⚠ PyAudio instalado pero con errores: {e}")
                self.warnings.append(f"PyAudio initialization error: {e}")
                
        except ImportError:
            print("✗ PyAudio no instalado")
            print("\nSolución:")
            print("  Ejecuta: python setup_dependencies.py")
            self.errors.append("PyAudio not installed")
    
    def verify_package(self, package_name, import_name=None):
        """Verifica un paquete Python."""
        if import_name is None:
            import_name = package_name
        
        try:
            module = __import__(import_name)
            version = getattr(module, '__version__', 'unknown')
            print(f"  ✓ {package_name}: {version}")
            self.results['packages'][package_name] = True
            return True
        except ImportError:
            print(f"  ✗ {package_name}: no instalado")
            self.results['packages'][package_name] = False
            return False
    
    def verify_python_packages(self):
        """Verifica paquetes Python requeridos."""
        self.print_header("Paquetes Python")
        
        packages = [
            ('customtkinter', 'customtkinter'),
            ('Pillow', 'PIL'),
            ('pytesseract', 'pytesseract'),
            ('mss', 'mss'),
            ('opencv-python', 'cv2'),
            ('SpeechRecognition', 'speech_recognition'),
            ('pynput', 'pynput'),
            ('keyboard', 'keyboard'),
            ('pyperclip', 'pyperclip'),
            ('yt-dlp', 'yt_dlp'),
        ]
        
        missing = []
        for package_name, import_name in packages:
            if not self.verify_package(package_name, import_name):
                missing.append(package_name)
        
        if missing:
            print(f"\n⚠ Paquetes faltantes: {', '.join(missing)}")
            print("\nSolución:")
            print("  pip install -r requirements.txt")
            self.errors.append(f"Missing packages: {', '.join(missing)}")
    
    def verify_project_structure(self):
        """Verifica estructura del proyecto."""
        self.print_header("Estructura del Proyecto")
        
        base_path = Path(__file__).parent
        
        required_dirs = [
            'core',
            'utils',
            'config',
            'gui'
        ]
        
        required_files = [
            'core/orchestrator.py',
            'core/youtube_extractor.py',
            'core/markdown_generator.py',
            'utils/ocr_manager.py',
            'utils/voice_manager.py',
            'utils/screenshot_manager.py',
            'utils/hotkey_manager.py',
            'gui/cerebro_digital.py',
            'main_gui.py'
        ]
        
        all_ok = True
        
        for dir_name in required_dirs:
            dir_path = base_path / dir_name
            if dir_path.exists():
                print(f"  ✓ {dir_name}/")
            else:
                print(f"  ✗ {dir_name}/ (falta)")
                all_ok = False
        
        print()
        
        for file_path in required_files:
            full_path = base_path / file_path
            if full_path.exists():
                print(f"  ✓ {file_path}")
            else:
                print(f"  ✗ {file_path} (falta)")
                all_ok = False
        
        if not all_ok:
            self.warnings.append("Some project files are missing")
    
    def generate_report(self):
        """Genera reporte final."""
        self.print_header("Reporte Final")
        
        print("\nEstado de Componentes:")
        print(f"  Python:      {'✓ OK' if self.results['python'] else '✗ FALTA'}")
        print(f"  Tesseract:   {'✓ OK' if self.results['tesseract'] else '✗ FALTA'}")
        print(f"  PyAudio:     {'✓ OK' if self.results['pyaudio'] else '✗ FALTA'}")
        print(f"  Micrófono:   {'✓ OK' if self.results['microphone'] else '✗ NO DETECTADO'}")
        
        packages_ok = sum(self.results['packages'].values())
        packages_total = len(self.results['packages'])
        print(f"  Paquetes:    {packages_ok}/{packages_total} instalados")
        
        if self.errors:
            print("\n❌ Errores Críticos:")
            for error in self.errors:
                print(f"  - {error}")
        
        if self.warnings:
            print("\n⚠️  Advertencias:")
            for warning in self.warnings:
                print(f"  - {warning}")
        
        # Determinar estado general
        critical_ok = (
            self.results['python'] and
            self.results['tesseract'] and
            self.results['pyaudio']
        )
        
        print("\n" + "="*70)
        if critical_ok and not self.errors:
            print("✓ ENTORNO LISTO - Puedes ejecutar: python main_gui.py")
        elif critical_ok:
            print("⚠ ENTORNO PARCIALMENTE LISTO - Revisa las advertencias")
        else:
            print("✗ ENTORNO INCOMPLETO - Ejecuta: python setup_dependencies.py")
        print("="*70 + "\n")
    
    def run_verification(self):
        """Ejecuta verificación completa."""
        print("\n" + "█"*70)
        print("  YouTube Study Assistant - Verificación de Entorno")
        print("█"*70)
        
        self.verify_python()
        self.verify_tesseract()
        self.verify_pyaudio()
        self.verify_python_packages()
        self.verify_project_structure()
        self.generate_report()


def main():
    """Punto de entrada."""
    verifier = EnvironmentVerifier()
    verifier.run_verification()


if __name__ == '__main__':
    main()
