"""
Gestión de directorios para el sistema de estudio.
Crea y valida la estructura de carpetas necesaria.
"""

import logging
from pathlib import Path
from typing import Optional

from utils.sanitizer import sanitize_filename
from config.settings import IMG_SUBFOLDER_NAME


logger = logging.getLogger(__name__)


class DirectoryManager:
    """
    Gestiona la creación y validación de la estructura de carpetas
    para el entorno de estudio.
    """
    
    def __init__(self):
        """Inicializa el gestor de directorios."""
        pass
    
    def create_study_folder(self, video_title: str, base_path: Path) -> Path:
        """
        Crea la carpeta principal de estudio con el nombre del video.
        
        Args:
            video_title: Título del video (será sanitizado)
            base_path: Ruta base donde crear la carpeta
        
        Returns:
            Path: Ruta completa a la carpeta de estudio creada
        
        Raises:
            OSError: Si hay problemas de permisos o espacio en disco
            ValueError: Si el título está vacío después de sanitizar
        """
        # Sanitizar el nombre del video
        sanitized_title = sanitize_filename(video_title)
        
        if not sanitized_title:
            raise ValueError("El título del video está vacío después de sanitizar")
        
        # Crear ruta completa
        study_folder = base_path / sanitized_title
        
        # Crear la carpeta (parents=True crea carpetas intermedias si no existen)
        try:
            study_folder.mkdir(parents=True, exist_ok=True)
            logger.info(f"Carpeta de estudio creada: {study_folder}")
            return study_folder
        except OSError as e:
            logger.error(f"Error al crear carpeta de estudio: {e}")
            raise
    
    def create_img_subfolder(self, study_folder: Path) -> Path:
        """
        Crea la subcarpeta /img dentro de la carpeta de estudio.
        
        Args:
            study_folder: Ruta a la carpeta de estudio principal
        
        Returns:
            Path: Ruta completa a la subcarpeta /img creada
        
        Raises:
            OSError: Si hay problemas al crear la subcarpeta
        """
        img_folder = study_folder / IMG_SUBFOLDER_NAME
        
        try:
            img_folder.mkdir(parents=True, exist_ok=True)
            logger.info(f"Subcarpeta de imágenes creada: {img_folder}")
            return img_folder
        except OSError as e:
            logger.error(f"Error al crear subcarpeta de imágenes: {e}")
            raise
    
    def validate_folder_structure(self, study_folder: Path) -> bool:
        """
        Valida que la estructura de carpetas sea correcta.
        
        Verifica que:
        - La carpeta principal existe y es un directorio
        - La subcarpeta /img existe y es un directorio
        
        Args:
            study_folder: Ruta a la carpeta de estudio a validar
        
        Returns:
            bool: True si la estructura es válida, False en caso contrario
        """
        if not study_folder.exists():
            logger.warning(f"La carpeta de estudio no existe: {study_folder}")
            return False
        
        if not study_folder.is_dir():
            logger.warning(f"La ruta no es un directorio: {study_folder}")
            return False
        
        img_folder = study_folder / IMG_SUBFOLDER_NAME
        if not img_folder.exists() or not img_folder.is_dir():
            logger.warning(f"La subcarpeta /img no existe o no es válida: {img_folder}")
            return False
        
        logger.info(f"Estructura de carpetas validada correctamente: {study_folder}")
        return True
    
    def get_folder_info(self, study_folder: Path) -> dict:
        """
        Obtiene información sobre la carpeta de estudio.
        
        Args:
            study_folder: Ruta a la carpeta de estudio
        
        Returns:
            dict: Información de la carpeta (ruta, tamaño, archivos, etc.)
        """
        if not study_folder.exists():
            return {
                'exists': False,
                'path': str(study_folder)
            }
        
        # Contar archivos en la carpeta
        files = list(study_folder.glob('*'))
        
        return {
            'exists': True,
            'path': str(study_folder),
            'is_valid': self.validate_folder_structure(study_folder),
            'file_count': len(files),
            'img_folder': str(study_folder / IMG_SUBFOLDER_NAME)
        }
