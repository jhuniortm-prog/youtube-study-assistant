"""
Orquestador principal del sistema YouTube Study Assistant.
Coordina todas las operaciones del flujo de preparación de estudio.
"""

import logging
from pathlib import Path
from typing import Dict, Optional

from .directory_manager import DirectoryManager
from .youtube_extractor import YouTubeExtractor
from .markdown_generator import MarkdownGenerator
from config.settings import DEFAULT_BASE_PATH


# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class StudyAssistantOrchestrator:
    """
    Coordina el flujo completo de preparación del entorno de estudio.
    
    Flujo de operaciones:
    1. Validar URL de YouTube
    2. Extraer metadatos del video
    3. Crear estructura de carpetas
    4. Descargar subtítulos
    5. Generar archivo Markdown maestro
    """
    
    def __init__(self):
        """Inicializa el orquestador con todas las dependencias."""
        self.directory_manager = DirectoryManager()
        self.youtube_extractor = YouTubeExtractor()
        self.markdown_generator = MarkdownGenerator()
    
    def prepare_study_environment(
        self, 
        youtube_url: str, 
        base_path: Optional[str] = None
    ) -> Dict:
        """
        Prepara el entorno de estudio completo para un video de YouTube.
        
        Args:
            youtube_url: URL del video de YouTube
            base_path: Ruta base donde crear las carpetas (opcional)
        
        Returns:
            dict: Resultado de la operación con la siguiente estructura:
                {
                    'success': bool,
                    'study_folder': str,
                    'img_folder': str,
                    'markdown_file': str,
                    'subtitle_file': str or None,
                    'metadata': dict,
                    'error': str or None
                }
        """
        result = {
            'success': False,
            'study_folder': None,
            'img_folder': None,
            'markdown_file': None,
            'subtitle_file': None,
            'metadata': None,
            'error': None
        }
        
        try:
            # Paso 1: Validar URL
            logger.info(f"Iniciando preparacion de entorno para: {youtube_url}")
            
            if not self.youtube_extractor.validate_url(youtube_url):
                raise ValueError("URL de YouTube no valida")
            
            # Paso 2: Extraer metadatos
            logger.info("Extrayendo metadatos del video...")
            metadata = self.youtube_extractor.extract_metadata(youtube_url)
            result['metadata'] = metadata
            
            # Paso 3: Crear estructura de carpetas
            logger.info("Creando estructura de carpetas...")
            base = Path(base_path) if base_path else DEFAULT_BASE_PATH
            
            study_folder = self.directory_manager.create_study_folder(
                metadata['title'], 
                base
            )
            result['study_folder'] = str(study_folder)
            
            img_folder = self.directory_manager.create_img_subfolder(study_folder)
            result['img_folder'] = str(img_folder)
            
            # Paso 4: Descargar subtítulos
            logger.info("Descargando subtitulos...")
            subtitle_file = self.youtube_extractor.download_subtitles(
                youtube_url, 
                study_folder
            )
            
            if subtitle_file:
                result['subtitle_file'] = str(subtitle_file)
                logger.info(f"Subtitulos descargados: {subtitle_file.name}")
            else:
                logger.warning("No se pudieron descargar subtitulos")
            
            # Paso 5: Generar archivo Markdown
            logger.info("Generando archivo Markdown maestro...")
            markdown_file = self.markdown_generator.generate_study_file(
                metadata, 
                study_folder
            )
            result['markdown_file'] = str(markdown_file)
            
            # Paso 6: Validar estructura completa
            if self.directory_manager.validate_folder_structure(study_folder):
                result['success'] = True
                logger.info("[OK] Entorno de estudio preparado exitosamente")
            else:
                raise Exception("La validacion de la estructura de carpetas fallo")
            
        except ValueError as e:
            error_msg = f"Error de validacion: {str(e)}"
            logger.error(error_msg)
            result['error'] = error_msg
            
        except Exception as e:
            error_msg = f"Error inesperado: {str(e)}"
            logger.error(error_msg)
            result['error'] = error_msg
        
        return result
    
    def get_summary(self, result: Dict) -> str:
        """
        Genera un resumen legible del resultado de la operación.
        
        Args:
            result: Diccionario de resultado de prepare_study_environment
        
        Returns:
            str: Resumen formateado
        """
        if not result['success']:
            return f"[ERROR] Error: {result['error']}"
        
        summary = f"""
[OK] Entorno de estudio preparado exitosamente

[FOLDER] Carpeta de estudio: {result['study_folder']}
[FOLDER] Carpeta de imagenes: {result['img_folder']}
[FILE] Archivo Markdown: {result['markdown_file']}
"""
        
        if result['subtitle_file']:
            summary += f"[SUBS] Subtitulos: {result['subtitle_file']}\n"
        else:
            summary += "[WARN] Subtitulos: No disponibles\n"
        
        if result['metadata']:
            summary += f"\n[VIDEO] Video: {result['metadata']['title']}\n"
            summary += f"[CHANNEL] Canal: {result['metadata']['channel']}\n"
            summary += f"[DATE] Fecha: {result['metadata']['upload_date']}\n"
        
        return summary
