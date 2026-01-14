"""
Script interactivo para verificar e instalar dependencias complejas.
Maneja la instalación de Tesseract OCR y PyAudio en Windows.
"""

import os
import sys
import subprocess
import platform
import urllib.request
from pathlib import Path


class DependencySetup:
    """Gestiona la instalación de dependencias complejas."""
    
    TESSERACT_INSTALLER_URL = "https://github.com/UB-Mannheim/tesseract/releases/download/v5.3.3/tesseract-ocr-w64-setup-5.3.3.20231005.exe"
    TESSERACT_COMMON_PATHS = [
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        r"C:\Tesseract-OCR\tesseract.exe"
    ]
    
    PYAUDIO_WHEELS = {
        "3.8": "https://download.lfd.uci.edu/pythonlibs/archived/PyAudio-0.2.11-cp38-cp38-win_amd64.whl",
        "3.9": "https://download.lfd.uci.edu/pythonlibs/archived/PyAudio-0.2.11-cp39-cp39-win_amd64.whl",
        "3.10": "https://download.lfd.uci.edu/pythonlibs/archived/PyAudio-0.2.11-cp310-cp310-win_amd64.whl",
        "3.11": "https://download.lfd.uci.edu/pythonlibs/archived/PyAudio-0.2.11-cp311-cp311-win_amd64.whl",
        "3.12": "https://download.lfd.uci.edu/pythonlibs/archived/PyAudio-0.2.13-cp312-cp312-win_amd64.whl"
    }
    
    def __init__(self):
        self.is_windows = platform.system() == "Windows"
        self.python_version = f"{sys.version_info.major}.{sys.version_info.minor}"
        
    def print_header(self, text):
        """Imprime encabezado formateado."""
        print("\n" + "="*70)
        print(f"  {text}")
        print("="*70 + "\n")
    
    def print_step(self, step_num, text):
        """Imprime paso numerado."""
        print(f"\n[{step_num}] {text}")
    
    def check_tesseract(self):
        """Verifica si Tesseract OCR está instalado."""
        self.print_header("Verificando Tesseract OCR")
        
        # Buscar en rutas comunes
        for path in self.TESSERACT_COMMON_PATHS:
            if os.path.exists(path):
                print(f"✓ Tesseract encontrado: {path}")
                
                # Verificar versión
                try:
                    result = subprocess.run(
                        [path, "--version"],
                        capture_output=True,
                        text=True,
                        timeout=5
                    )
                    version = result.stdout.split('\n')[0]
                    print(f"✓ Versión: {version}")
                    return True
                except Exception as e:
                    print(f"⚠ Error al verificar versión: {e}")
                    return True  # Existe pero no se pudo verificar versión
        
        print("✗ Tesseract OCR no encontrado")
        return False
    
    def install_tesseract(self):
        """Guía la instalación de Tesseract OCR."""
        self.print_header("Instalación de Tesseract OCR")
        
        if not self.is_windows:
            print("Este script está optimizado para Windows.")
            print("Para Linux/Mac, instala Tesseract con tu gestor de paquetes:")
            print("  - Ubuntu/Debian: sudo apt-get install tesseract-ocr")
            print("  - Mac: brew install tesseract")
            return False
        
        print("Tesseract OCR es necesario para la funcionalidad de captura de timestamps.")
        print(f"\nInstalador oficial: {self.TESSERACT_INSTALLER_URL}")
        
        response = input("\n¿Deseas descargar el instalador ahora? (s/n): ").lower()
        
        if response == 's':
            self.print_step(1, "Descargando instalador de Tesseract...")
            
            downloads_folder = Path.home() / "Downloads"
            installer_path = downloads_folder / "tesseract-installer.exe"
            
            try:
                urllib.request.urlretrieve(
                    self.TESSERACT_INSTALLER_URL,
                    installer_path
                )
                print(f"✓ Instalador descargado: {installer_path}")
                
                self.print_step(2, "Ejecutando instalador...")
                print("\nIMPORTANTE: Durante la instalación:")
                print("  1. Acepta la ruta por defecto: C:\\Program Files\\Tesseract-OCR")
                print("  2. Asegúrate de marcar 'Add to PATH' si está disponible")
                print("  3. Completa la instalación normalmente")
                
                input("\nPresiona ENTER para abrir el instalador...")
                
                # Abrir instalador
                os.startfile(str(installer_path))
                
                print("\n⏳ Esperando a que completes la instalación...")
                input("Presiona ENTER cuando hayas terminado la instalación...")
                
                # Verificar instalación
                if self.check_tesseract():
                    print("\n✓ Tesseract instalado correctamente")
                    return True
                else:
                    print("\n⚠ No se pudo verificar la instalación de Tesseract")
                    print("Verifica que se instaló en una de estas rutas:")
                    for path in self.TESSERACT_COMMON_PATHS:
                        print(f"  - {path}")
                    return False
                    
            except Exception as e:
                print(f"\n✗ Error al descargar instalador: {e}")
                print(f"\nDescarga manualmente desde: {self.TESSERACT_INSTALLER_URL}")
                return False
        else:
            print("\nPuedes instalar Tesseract manualmente:")
            print(f"1. Descarga desde: {self.TESSERACT_INSTALLER_URL}")
            print("2. Ejecuta el instalador")
            print("3. Vuelve a ejecutar este script para verificar")
            return False
    
    def check_pyaudio(self):
        """Verifica si PyAudio está instalado."""
        self.print_header("Verificando PyAudio")
        
        try:
            import pyaudio
            print(f"✓ PyAudio instalado: versión {pyaudio.__version__}")
            
            # Probar inicialización
            p = pyaudio.PyAudio()
            device_count = p.get_device_count()
            print(f"✓ Dispositivos de audio detectados: {device_count}")
            p.terminate()
            
            return True
        except ImportError:
            print("✗ PyAudio no instalado")
            return False
        except Exception as e:
            print(f"⚠ PyAudio instalado pero con errores: {e}")
            return False
    
    def install_pyaudio(self):
        """Instala PyAudio usando wheels precompilados."""
        self.print_header("Instalación de PyAudio")
        
        if not self.is_windows:
            print("Para Linux/Mac, instala PyAudio con:")
            print("  pip install pyaudio")
            print("\nSi falla, instala las dependencias del sistema primero:")
            print("  - Ubuntu/Debian: sudo apt-get install portaudio19-dev")
            print("  - Mac: brew install portaudio")
            return False
        
        # Verificar versión de Python
        if self.python_version not in self.PYAUDIO_WHEELS:
            print(f"✗ No hay wheel disponible para Python {self.python_version}")
            print(f"Versiones soportadas: {', '.join(self.PYAUDIO_WHEELS.keys())}")
            return False
        
        wheel_url = self.PYAUDIO_WHEELS[self.python_version]
        wheel_filename = wheel_url.split('/')[-1]
        
        print(f"Python {self.python_version} detectado")
        print(f"Wheel: {wheel_filename}")
        
        response = input("\n¿Deseas instalar PyAudio ahora? (s/n): ").lower()
        
        if response == 's':
            self.print_step(1, "Descargando wheel de PyAudio...")
            
            temp_folder = Path.home() / "AppData" / "Local" / "Temp"
            wheel_path = temp_folder / wheel_filename
            
            try:
                urllib.request.urlretrieve(wheel_url, wheel_path)
                print(f"✓ Wheel descargado: {wheel_path}")
                
                self.print_step(2, "Instalando PyAudio...")
                
                result = subprocess.run(
                    [sys.executable, "-m", "pip", "install", str(wheel_path)],
                    capture_output=True,
                    text=True
                )
                
                if result.returncode == 0:
                    print("✓ PyAudio instalado correctamente")
                    
                    # Limpiar wheel
                    try:
                        wheel_path.unlink()
                    except:
                        pass
                    
                    return True
                else:
                    print(f"✗ Error al instalar: {result.stderr}")
                    return False
                    
            except Exception as e:
                print(f"\n✗ Error: {e}")
                print("\nIntenta instalar manualmente:")
                print(f"1. Descarga: {wheel_url}")
                print(f"2. Ejecuta: pip install {wheel_filename}")
                return False
        else:
            print("\nPuedes instalar PyAudio manualmente más tarde.")
            return False
    
    def install_python_packages(self):
        """Instala paquetes Python del requirements.txt."""
        self.print_header("Instalando paquetes Python")
        
        requirements_file = Path(__file__).parent / "requirements.txt"
        
        if not requirements_file.exists():
            print(f"✗ No se encontró requirements.txt en {requirements_file}")
            return False
        
        print(f"Instalando desde: {requirements_file}")
        
        try:
            result = subprocess.run(
                [sys.executable, "-m", "pip", "install", "-r", str(requirements_file)],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                print("✓ Paquetes instalados correctamente")
                return True
            else:
                print(f"⚠ Algunos paquetes fallaron:\n{result.stderr}")
                return False
                
        except Exception as e:
            print(f"✗ Error al instalar paquetes: {e}")
            return False
    
    def run_setup(self):
        """Ejecuta el proceso completo de setup."""
        print("\n" + "█"*70)
        print("  YouTube Study Assistant - Setup de Dependencias")
        print("█"*70)
        
        # 1. Instalar paquetes Python básicos
        self.install_python_packages()
        
        # 2. Verificar/Instalar Tesseract
        if not self.check_tesseract():
            self.install_tesseract()
        
        # 3. Verificar/Instalar PyAudio
        if not self.check_pyaudio():
            self.install_pyaudio()
        
        # Resumen final
        self.print_header("Resumen de Instalación")
        
        tesseract_ok = self.check_tesseract()
        pyaudio_ok = self.check_pyaudio()
        
        print(f"Tesseract OCR: {'✓ OK' if tesseract_ok else '✗ FALTA'}")
        print(f"PyAudio:       {'✓ OK' if pyaudio_ok else '✗ FALTA'}")
        
        if tesseract_ok and pyaudio_ok:
            print("\n✓ Todas las dependencias están listas")
            print("\nPuedes ejecutar la aplicación con:")
            print("  python main_gui.py")
        else:
            print("\n⚠ Algunas dependencias faltan")
            print("Ejecuta 'python verify_environment.py' para diagnóstico completo")
        
        print("\n" + "█"*70 + "\n")


def main():
    """Punto de entrada del script."""
    setup = DependencySetup()
    setup.run_setup()


if __name__ == '__main__':
    main()
