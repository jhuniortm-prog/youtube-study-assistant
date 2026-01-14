"""
Configuraciones globales del sistema YouTube Study Assistant.
"""

from pathlib import Path


# Rutas por defecto
DEFAULT_BASE_PATH = Path("./estudios")
IMG_SUBFOLDER_NAME = "img"

# Configuración de subtítulos
SUBTITLE_LANGUAGES = ['es', 'en']  # Español e inglés
SUBTITLE_FORMAT = 'srt'

# Configuración de nombres de archivo
MAX_FILENAME_LENGTH = 200

# Plantilla de Markdown
MARKDOWN_TEMPLATE_BODY = """# 1. Introducción

# 2. Notas Cronológicas
<!-- Formato: - **[[MM:SS]] Título:** Nota -->

# 3. Registro Visual
<!-- Capturas referenciadas aquí -->

# 4. Síntesis Final
"""

# Configuración de yt-dlp
YDL_OPTS_METADATA = {
    'quiet': True,
    'no_warnings': True,
    'extract_flat': False,
}

YDL_OPTS_SUBTITLES = {
    'writesubtitles': True,
    'writeautomaticsub': True,
    'subtitleslangs': SUBTITLE_LANGUAGES,
    'subtitlesformat': SUBTITLE_FORMAT,
    'skip_download': True,
    'quiet': False,
    'no_warnings': False,
}

# Formato de fecha
DATE_FORMAT = "%Y-%m-%d"

# ============================================================================
# CONFIGURACIÓN DE GUI - FASE 2
# ============================================================================

# Configuración de Ventana
GUI_WINDOW_SIZE = (400, 600)
GUI_OPACITY = 0.95
GUI_ALWAYS_ON_TOP = True
GUI_THEME = "dark-blue"
GUI_APPEARANCE_MODE = "dark"

# Configuración de Tesseract OCR
TESSERACT_PATHS = [
    r"C:\Program Files\Tesseract-OCR\tesseract.exe",
    r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
    r"C:\Tesseract-OCR\tesseract.exe"
]

# Configuración de OCR
OCR_CONFIG = '--psm 7 --oem 3 -c tessedit_char_whitelist=0123456789:'
OCR_REGION_FILE = Path(__file__).parent / 'ocr_region.json'

# Configuración de Reconocimiento de Voz
VOICE_LANGUAGE = 'es-ES'
VOICE_TIMEOUT = 5  # segundos
VOICE_PHRASE_TIME_LIMIT = 15  # segundos

# Atajos Globales (usando teclas de pynput)
HOTKEYS = {
    'nota_rapida': {'ctrl_l', 'alt_l', 'n'},
    'captura': {'ctrl_l', 'alt_l', 's'},
    'dictado': {'ctrl_l', 'alt_l', 'm'},
    'smart_paste': {'ctrl_l', 'alt_l', 'v'}
}

# Nombres descriptivos de atajos
HOTKEY_NAMES = {
    'nota_rapida': 'Ctrl+Alt+N - Nota Rápida con OCR',
    'captura': 'Ctrl+Alt+S - Captura Inteligente',
    'dictado': 'Ctrl+Alt+M - Dictado por Voz',
    'smart_paste': 'Ctrl+Alt+V - Smart Paste'
}
