"""
Generador de archivos Markdown para el sistema de estudio.
Crea archivos .md con cabecera YAML y estructura de notas.
"""

import logging
from pathlib import Path
from typing import Dict

from config.settings import MARKDOWN_TEMPLATE_BODY
from utils.sanitizer import sanitize_filename


logger = logging.getLogger(__name__)


class MarkdownGenerator:
    """
    Genera archivos Markdown con plantilla de estudio.
    """
    
    def __init__(self):
        """Inicializa el generador de Markdown."""
        pass
    
    def _build_yaml_header(self, metadata: Dict[str, str]) -> str:
        """
        Construye la cabecera YAML con los metadatos del video.
        
        Args:
            metadata: Diccionario con metadatos (title, url, upload_date)
        
        Returns:
            str: Cabecera YAML formateada
        """
        yaml_header = f"""---
titulo: "{metadata.get('title', 'Sin título')}"
url: "{metadata.get('url', '')}"
fecha_video: {metadata.get('upload_date', '')}
---
"""
        return yaml_header
    
    def _build_body_template(self) -> str:
        """
        Construye el cuerpo del archivo Markdown con la estructura de notas.
        
        Returns:
            str: Plantilla del cuerpo del documento
        """
        return MARKDOWN_TEMPLATE_BODY
    
    def generate_study_file(self, metadata: Dict[str, str], output_path: Path) -> Path:
        """
        Genera el archivo Markdown maestro para tomar notas.
        
        El archivo incluye:
        - Cabecera YAML con metadatos
        - Estructura de 4 secciones para tomar notas
        
        Args:
            metadata: Diccionario con metadatos del video
            output_path: Carpeta donde guardar el archivo
        
        Returns:
            Path: Ruta al archivo .md generado
        
        Raises:
            ValueError: Si los metadatos están incompletos
            OSError: Si hay error al escribir el archivo
        """
        # Validar metadatos
        required_fields = ['title', 'url', 'upload_date']
        for field in required_fields:
            if field not in metadata:
                raise ValueError(f"Falta el campo requerido en metadatos: {field}")
        
        # Construir contenido del archivo
        yaml_header = self._build_yaml_header(metadata)
        body = self._build_body_template()
        full_content = yaml_header + "\n" + body
        
        # Crear nombre de archivo sanitizado
        title = metadata['title']
        sanitized_title = sanitize_filename(title)
        filename = f"{sanitized_title}.md"
        file_path = output_path / filename
        
        try:
            # Escribir archivo con encoding UTF-8 explícito
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(full_content)
            
            logger.info(f"Archivo Markdown generado: {file_path}")
            return file_path
            
        except OSError as e:
            logger.error(f"Error al escribir archivo Markdown: {e}")
            raise
    
    def validate_markdown_file(self, file_path: Path) -> bool:
        """
        Valida que el archivo Markdown existe y tiene contenido.
        
        Args:
            file_path: Ruta al archivo .md a validar
        
        Returns:
            bool: True si el archivo es válido
        """
        if not file_path.exists():
            logger.warning(f"El archivo Markdown no existe: {file_path}")
            return False
        
        if not file_path.is_file():
            logger.warning(f"La ruta no es un archivo: {file_path}")
            return False
        
        # Verificar que tiene contenido
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                if not content or len(content) < 50:
                    logger.warning(f"El archivo Markdown está vacío o es muy corto: {file_path}")
                    return False
        except Exception as e:
            logger.error(f"Error al leer archivo Markdown: {e}")
            return False
        
        logger.info(f"Archivo Markdown validado correctamente: {file_path}")
        return True
    
    def get_markdown_preview(self, metadata: Dict[str, str], lines: int = 10) -> str:
        """
        Genera una vista previa del contenido Markdown que se generará.
        
        Args:
            metadata: Diccionario con metadatos del video
            lines: Número de líneas a mostrar en la vista previa
        
        Returns:
            str: Vista previa del contenido
        """
        yaml_header = self._build_yaml_header(metadata)
        body = self._build_body_template()
        full_content = yaml_header + "\n" + body
        
        preview_lines = full_content.split('\n')[:lines]
        return '\n'.join(preview_lines) + '\n...'
