"""
Extractor de contenido de YouTube usando yt-dlp.
Maneja la extracción de metadatos y descarga de subtítulos.

VERSIÓN FINAL: Descarga directa de subtítulos desde YouTube
- Usa yt-dlp solo para obtener metadata y URLs de subtítulos
- Descarga subtítulos directamente con HTTP requests
- Convierte XML/VTT a SRT según sea necesario
"""

import logging
import re
from pathlib import Path
from typing import Optional, Dict, Tuple
from datetime import datetime
import xml.etree.ElementTree as ET

import yt_dlp
import requests

from config.settings import DATE_FORMAT
from utils.sanitizer import sanitize_filename


logger = logging.getLogger(__name__)


class YouTubeExtractor:
    """
    Extrae metadatos y descarga subtítulos de videos de YouTube.
    Implementa descarga directa desde YouTube bypassing yt-dlp download issues.
    """
    
    def __init__(self):
        """Inicializa el extractor de YouTube."""
        pass
    
    def validate_url(self, url: str) -> bool:
        """
        Valida que la URL sea de YouTube.
        
        Args:
            url: URL a validar
        
        Returns:
            bool: True si es una URL válida de YouTube
        """
        youtube_regex = r'(https?://)?(www\.)?(youtube\.com/watch\?v=|youtu\.be/)[\w-]+'
        return bool(re.match(youtube_regex, url))
    
    def extract_metadata(self, url: str) -> Dict[str, str]:
        """
        Extrae metadatos del video de YouTube sin descargarlo.
        
        Args:
            url: URL del video de YouTube
        
        Returns:
            dict: Diccionario con metadatos del video
        
        Raises:
            ValueError: Si la URL no es válida
            Exception: Si hay error al extraer metadatos
        """
        if not self.validate_url(url):
            raise ValueError(f"URL de YouTube no válida: {url}")
        
        try:
            # Configuración mínima para extracción de metadatos
            ydl_opts_metadata = {
                'quiet': True,
                'no_warnings': True,
                'extract_flat': False,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts_metadata) as ydl:
                logger.info(f"Extrayendo metadatos de: {url}")
                info = ydl.extract_info(url, download=False)
                
                # Extraer y formatear fecha
                upload_date_str = info.get('upload_date', '')
                if upload_date_str:
                    upload_date = datetime.strptime(upload_date_str, '%Y%m%d')
                    formatted_date = upload_date.strftime(DATE_FORMAT)
                else:
                    formatted_date = datetime.now().strftime(DATE_FORMAT)
                
                metadata = {
                    'title': info.get('title', 'Sin título'),
                    'channel': info.get('uploader', 'Canal desconocido'),
                    'upload_date': formatted_date,
                    'url': url
                }
                
                logger.info(f"Metadatos extraídos: {metadata['title']}")
                return metadata
                
        except Exception as e:
            logger.error(f"Error al extraer metadatos: {e}")
            raise
    
    def download_subtitles(self, url: str, output_path: Path) -> Optional[Path]:
        """
        Descarga subtítulos directamente desde YouTube.
        
        ESTRATEGIA DIRECTA:
        1. Extraer video ID y metadata con yt-dlp (sin descargar)
        2. Obtener lista de subtítulos disponibles del info_dict
        3. Seleccionar mejor subtítulo (prioridad: es > en)
        4. Descargar subtítulo directamente con requests
        5. Convertir a SRT si es necesario
        
        Args:
            url: URL del video de YouTube
            output_path: Carpeta donde guardar
        
        Returns:
            Path al archivo .srt o None
        """
        try:
            logger.info("=" * 70)
            logger.info("DESCARGA DIRECTA DE SUBTÍTULOS DESDE YOUTUBE")
            logger.info("=" * 70)
            
            # Paso 1: Extraer video ID
            video_id = self._extract_video_id(url)
            if not video_id:
                logger.error("No se pudo extraer video ID")
                return None
            
            logger.info(f"Video ID: {video_id}")
            
            # Paso 2: Obtener info del video (solo metadata, no descarga)
            logger.info("Obteniendo metadata del video...")
            info_dict = self._get_video_info_minimal(url)
            
            title = info_dict.get('title', 'video')
            sanitized_title = sanitize_filename(title)
            
            # Paso 3: Obtener lista de subtítulos
            manual_subs = info_dict.get('subtitles', {})
            auto_subs = info_dict.get('automatic_captions', {})
            
            logger.info(f"Subtítulos manuales disponibles: {list(manual_subs.keys())}")
            logger.info(f"Subtítulos automáticos disponibles: {list(auto_subs.keys())}")
            
            if not manual_subs and not auto_subs:
                logger.warning("No hay subtítulos disponibles")
                return None
            
            # Paso 4: Seleccionar mejor subtítulo
            subtitle_url, subtitle_lang, subtitle_ext = self._select_best_subtitle_url(
                manual_subs, auto_subs
            )
            
            if not subtitle_url:
                logger.error("No se pudo obtener URL de subtítulo")
                return None
            
            logger.info(f"Descargando subtítulo: {subtitle_lang} ({subtitle_ext})")
            logger.info(f"URL: {subtitle_url[:80]}...")
            
            # Paso 5: Descargar subtítulo directamente con requests
            response = requests.get(subtitle_url, timeout=30)
            response.raise_for_status()
            
            logger.info(f"✓ Subtítulo descargado ({len(response.content)} bytes)")
            
            # Paso 6: Guardar y convertir según formato
            if subtitle_ext in ['srv3', 'xml']:
                # YouTube XML format
                xml_path = output_path / f"{sanitized_title}.{subtitle_lang}.xml"
                xml_path.write_bytes(response.content)
                logger.info(f"Guardado como XML: {xml_path.name}")
                
                # Convertir XML a SRT
                srt_path = self._convert_youtube_xml_to_srt(xml_path)
                if srt_path:
                    try:
                        xml_path.unlink()  # Eliminar XML
                        logger.info("✓ XML eliminado después de conversión")
                    except:
                        pass
                    logger.info("=" * 70)
                    logger.info(f"✓ ÉXITO: {srt_path.name}")
                    logger.info("=" * 70)
                    return srt_path
            
            elif subtitle_ext == 'vtt':
                # VTT format
                vtt_path = output_path / f"{sanitized_title}.{subtitle_lang}.vtt"
                vtt_path.write_bytes(response.content)
                logger.info(f"Guardado como VTT: {vtt_path.name}")
                
                # Convertir VTT a SRT
                srt_path = self._convert_vtt_to_srt(vtt_path)
                if srt_path:
                    logger.info("=" * 70)
                    logger.info(f"✓ ÉXITO: {srt_path.name}")
                    logger.info("=" * 70)
                    return srt_path
            
            else:
                # Asumir SRT o guardar como está
                srt_path = output_path / f"{sanitized_title}.{subtitle_lang}.srt"
                srt_path.write_bytes(response.content)
                logger.info("=" * 70)
                logger.info(f"✓ ÉXITO: {srt_path.name}")
                logger.info("=" * 70)
                return srt_path
            
            logger.error("No se pudo procesar el subtítulo")
            return None
            
        except Exception as e:
            logger.error(f"Error al descargar subtítulos: {e}")
            logger.error("=" * 70)
            return None
    
    def _extract_video_id(self, url: str) -> Optional[str]:
        """Extrae video ID de URL de YouTube."""
        patterns = [
            r'(?:v=|\/)([0-9A-Za-z_-]{11}).*',
            r'(?:embed\/)([0-9A-Za-z_-]{11})',
            r'(?:watch\?v=)([0-9A-Za-z_-]{11})',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        
        return None
    
    def _get_video_info_minimal(self, url: str) -> dict:
        """Obtiene info mínima del video (solo metadata, no descarga)."""
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
            'extract_flat': False,
            'skip_download': True,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            return ydl.extract_info(url, download=False)
    
    def _select_best_subtitle_url(self, manual_subs: dict, auto_subs: dict) -> Tuple[Optional[str], Optional[str], Optional[str]]:
        """
        Selecciona mejor URL de subtítulo.
        
        Returns:
            (url, lang, ext) tuple
        """
        # Prioridad 1: Manual español
        for lang in ['es', 'es-ES', 'es-MX', 'es-419', 'es-AR', 'es-CL']:
            if lang in manual_subs:
                url, ext = self._get_subtitle_url_from_formats(manual_subs[lang])
                if url:
                    logger.info(f"Seleccionado: Manual {lang}")
                    return url, lang, ext
        
        # Prioridad 2: Manual inglés
        for lang in ['en', 'en-US', 'en-GB']:
            if lang in manual_subs:
                url, ext = self._get_subtitle_url_from_formats(manual_subs[lang])
                if url:
                    logger.info(f"Seleccionado: Manual {lang}")
                    return url, lang, ext
        
        # Prioridad 3: Auto español
        for lang in ['es', 'es-ES', 'es-MX', 'es-419', 'es-AR', 'es-CL']:
            if lang in auto_subs:
                url, ext = self._get_subtitle_url_from_formats(auto_subs[lang])
                if url:
                    logger.info(f"Seleccionado: Automático {lang}")
                    return url, lang, ext
        
        # Prioridad 4: Auto inglés
        for lang in ['en', 'en-US', 'en-GB']:
            if lang in auto_subs:
                url, ext = self._get_subtitle_url_from_formats(auto_subs[lang])
                if url:
                    logger.info(f"Seleccionado: Automático {lang}")
                    return url, lang, ext
        
        # Prioridad 5: Cualquier otro
        all_subs = {**manual_subs, **auto_subs}
        if all_subs:
            lang = list(all_subs.keys())[0]
            url, ext = self._get_subtitle_url_from_formats(all_subs[lang])
            if url:
                logger.info(f"Seleccionado: Cualquier disponible ({lang})")
                return url, lang, ext
        
        return None, None, None
    
    def _get_subtitle_url_from_formats(self, formats: list) -> Tuple[Optional[str], Optional[str]]:
        """
        Extrae URL del mejor formato disponible.
        
        Returns:
            (url, ext) tuple
        """
        # Preferir srv3 (YouTube XML), vtt, o srt
        for fmt in formats:
            ext = fmt.get('ext', '')
            if ext in ['srv3', 'xml', 'vtt', 'srt']:
                return fmt.get('url'), ext
        
        # Tomar el primero disponible
        if formats:
            return formats[0].get('url'), formats[0].get('ext', 'unknown')
        
        return None, None
    
    def _convert_youtube_xml_to_srt(self, xml_path: Path) -> Optional[Path]:
        """Convierte XML de YouTube (srv3) a SRT."""
        try:
            logger.info(f"Convirtiendo XML a SRT: {xml_path.name}")
            
            tree = ET.parse(xml_path)
            root = tree.getroot()
            
            srt_lines = []
            index = 1
            
            for text_elem in root.findall('.//text'):
                start = float(text_elem.get('start', 0))
                duration = float(text_elem.get('dur', 0))
                end = start + duration
                
                text = text_elem.text or ''
                text = text.strip()
                
                if not text:
                    continue
                
                # Formato SRT
                start_time = self._seconds_to_srt_time(start)
                end_time = self._seconds_to_srt_time(end)
                
                srt_lines.append(f"{index}")
                srt_lines.append(f"{start_time} --> {end_time}")
                srt_lines.append(text)
                srt_lines.append("")
                
                index += 1
            
            # Guardar SRT
            srt_path = xml_path.with_suffix('.srt')
            srt_path.write_text('\n'.join(srt_lines), encoding='utf-8')
            
            logger.info(f"✓ Convertido XML→SRT: {srt_path.name} ({index-1} entradas)")
            return srt_path
            
        except Exception as e:
            logger.error(f"Error al convertir XML a SRT: {e}")
            return None
    
    def _convert_vtt_to_srt(self, vtt_path: Path) -> Optional[Path]:
        """Convierte archivo VTT a SRT."""
        try:
            logger.info(f"Convirtiendo VTT a SRT: {vtt_path.name}")
            
            # Leer contenido VTT
            with open(vtt_path, 'r', encoding='utf-8') as f:
                vtt_content = f.read()
            
            # Conversión básica VTT a SRT
            # 1. Eliminar header WEBVTT
            srt_content = re.sub(r'WEBVTT\n\n', '', vtt_content)
            srt_content = re.sub(r'WEBVTT.*?\n\n', '', srt_content, flags=re.DOTALL)
            
            # 2. Reemplazar timestamps (00:00:00.000 -> 00:00:00,000)
            srt_content = re.sub(r'(\d{2}:\d{2}:\d{2})\.(\d{3})', r'\1,\2', srt_content)
            
            # 3. Eliminar líneas de estilo/metadata
            srt_content = re.sub(r'<[^>]+>', '', srt_content)
            srt_content = re.sub(r'STYLE\n.*?\n\n', '', srt_content, flags=re.DOTALL)
            
            # Generar nombre de archivo SRT
            srt_path = vtt_path.with_suffix('.srt')
            
            # Guardar SRT
            with open(srt_path, 'w', encoding='utf-8') as f:
                f.write(srt_content)
            
            logger.info(f"✓ Convertido VTT→SRT: {srt_path.name}")
            
            # Eliminar archivo VTT original
            try:
                vtt_path.unlink()
                logger.info(f"✓ Archivo VTT eliminado: {vtt_path.name}")
            except Exception as e:
                logger.warning(f"No se pudo eliminar VTT: {e}")
            
            return srt_path
            
        except Exception as e:
            logger.error(f"Error al convertir VTT a SRT: {e}")
            return None
    
    def _seconds_to_srt_time(self, seconds: float) -> str:
        """Convierte segundos a formato SRT (HH:MM:SS,mmm)."""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)
        
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
    
    def get_video_info(self, url: str) -> dict:
        """
        Obtiene información completa del video (wrapper de extract_metadata).
        
        Args:
            url: URL del video de YouTube
        
        Returns:
            dict: Metadatos del video
        """
        return self.extract_metadata(url)
