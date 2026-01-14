"""
Gestor de capturas de pantalla.
Maneja captura completa y por región con mss.
"""

import logging
from pathlib import Path
from datetime import datetime
from typing import Optional, Tuple

try:
    import mss
    from PIL import Image
except ImportError:
    raise ImportError("Dependencias faltantes: pip install mss Pillow")


logger = logging.getLogger(__name__)


class ScreenshotError(Exception):
    """Excepción para errores de captura."""
    pass


class ScreenshotManager:
    """Gestiona capturas de pantalla."""
    
    def __init__(self, study_folder: Optional[Path] = None):
        """
        Inicializa el gestor de capturas.
        
        Args:
            study_folder: Carpeta del estudio activo
        """
        self.study_folder = study_folder
        self.img_folder = None
        self.capture_count = 0
        
        if study_folder:
            self.set_study_folder(study_folder)
        
        logger.info("ScreenshotManager inicializado")
    
    def set_study_folder(self, study_folder: Path):
        """
        Configura la carpeta del estudio activo.
        
        Args:
            study_folder: Carpeta del estudio
        """
        self.study_folder = Path(study_folder)
        self.img_folder = self.study_folder / 'img'
        
        # Crear carpeta img si no existe
        self.img_folder.mkdir(parents=True, exist_ok=True)
        
        logger.info(f"Carpeta de imágenes: {self.img_folder}")
    
    def capture_fullscreen(self) -> str:
        """
        Captura pantalla completa.
        
        Returns:
            Ruta relativa de la imagen guardada (img/captura_...png)
        """
        if not self.img_folder:
            raise ScreenshotError(
                "No hay carpeta de estudio configurada. "
                "Llama a set_study_folder() primero."
            )
        
        try:
            # Generar nombre de archivo
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"captura_{timestamp}.png"
            filepath = self.img_folder / filename
            
            # Capturar pantalla con mss
            with mss.mss() as sct:
                # Monitor 1 (pantalla principal)
                monitor = sct.monitors[1]
                
                # Capturar
                screenshot = sct.grab(monitor)
                
                # Convertir a PIL Image y guardar
                img = Image.frombytes('RGB', screenshot.size, screenshot.rgb)
                img.save(filepath, 'PNG')
            
            self.capture_count += 1
            logger.info(f"Captura guardada: {filename}")
            
            # Retornar ruta relativa
            return f"img/{filename}"
            
        except Exception as e:
            logger.error(f"Error al capturar pantalla: {e}")
            raise ScreenshotError(f"Error en captura: {e}")
    
    def capture_region(self, x: int, y: int, width: int, height: int) -> str:
        """
        Captura región específica de la pantalla.
        
        Args:
            x: Coordenada X superior izquierda
            y: Coordenada Y superior izquierda
            width: Ancho de la región
            height: Alto de la región
        
        Returns:
            Ruta relativa de la imagen guardada
        """
        if not self.img_folder:
            raise ScreenshotError("No hay carpeta de estudio configurada")
        
        try:
            # Generar nombre
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"captura_region_{timestamp}.png"
            filepath = self.img_folder / filename
            
            # Capturar región
            with mss.mss() as sct:
                monitor = {
                    "top": y,
                    "left": x,
                    "width": width,
                    "height": height
                }
                
                screenshot = sct.grab(monitor)
                img = Image.frombytes('RGB', screenshot.size, screenshot.rgb)
                img.save(filepath, 'PNG')
            
            self.capture_count += 1
            logger.info(f"Captura de región guardada: {filename}")
            
            return f"img/{filename}"
            
        except Exception as e:
            logger.error(f"Error al capturar región: {e}")
            raise ScreenshotError(f"Error en captura de región: {e}")
    
    def get_markdown_reference(self, image_path: str, caption: str = "Captura") -> str:
        """
        Genera referencia Markdown para imagen.
        
        Args:
            image_path: Ruta relativa de la imagen (img/...)
            caption: Texto alternativo/caption
        
        Returns:
            String Markdown: ![caption](image_path)
        """
        return f"![{caption}]({image_path})"
    
    def get_capture_count(self) -> int:
        """Retorna número de capturas realizadas en esta sesión."""
        return self.capture_count
    
    def list_captures(self) -> list:
        """
        Lista todas las capturas en la carpeta img.
        
        Returns:
            Lista de nombres de archivo
        """
        if not self.img_folder or not self.img_folder.exists():
            return []
        
        captures = sorted(self.img_folder.glob("captura_*.png"))
        return [cap.name for cap in captures]
