# Documentación Técnica - YouTube Study Assistant Backend

## Arquitectura del Sistema

### Principios de Diseño

1. **Separación de Responsabilidades (SRP)**: Cada clase tiene una única responsabilidad bien definida.
2. **Inversión de Dependencias**: El orquestador coordina pero no implementa lógica de negocio.
3. **Preparado para GUI**: Todas las operaciones retornan diccionarios estructurados.

### Diagrama de Flujo

```
Usuario/GUI
    ↓
StudyAssistantOrchestrator
    ↓
    ├─→ YouTubeExtractor (valida URL, extrae metadatos, descarga subtítulos)
    ├─→ DirectoryManager (crea carpetas, valida estructura)
    └─→ MarkdownGenerator (genera archivo .md con UTF-8)
```

## Clases Principales

### 1. DirectoryManager

**Ubicación:** `core/directory_manager.py`

**Responsabilidad:** Gestión del sistema de archivos.

**Métodos públicos:**
- `create_study_folder(video_title, base_path) -> Path`
- `create_img_subfolder(study_folder) -> Path`
- `validate_folder_structure(study_folder) -> bool`
- `get_folder_info(study_folder) -> dict`

**Dependencias:**
- `utils.sanitizer.sanitize_filename`
- `config.settings.IMG_SUBFOLDER_NAME`

**Manejo de errores:**
- `OSError`: Problemas de permisos o espacio en disco
- `ValueError`: Título vacío después de sanitizar

---

### 2. YouTubeExtractor

**Ubicación:** `core/youtube_extractor.py`

**Responsabilidad:** Interacción con yt-dlp para extraer contenido.

**Métodos públicos:**
- `validate_url(url) -> bool`
- `extract_metadata(url) -> dict`
- `download_subtitles(url, output_path) -> Optional[Path]`
- `get_video_info(url) -> dict`

**Configuración yt-dlp:**

Para metadatos:
```python
{
    'quiet': True,
    'no_warnings': True,
    'extract_flat': False
}
```

Para subtítulos:
```python
{
    'writesubtitles': True,
    'writeautomaticsub': True,
    'subtitleslangs': ['es', 'en'],
    'subtitlesformat': 'srt',
    'skip_download': True
}
```

**Prioridad de subtítulos:**
1. Manuales en español
2. Manuales en inglés
3. Automáticos en español
4. Automáticos en inglés

**Manejo de errores:**
- `ValueError`: URL inválida
- `Exception`: Video privado, eliminado, o error de red
- Retorna `None` si no hay subtítulos (no lanza excepción)

---

### 3. MarkdownGenerator

**Ubicación:** `core/markdown_generator.py`

**Responsabilidad:** Generación de archivos Markdown con encoding UTF-8.

**Métodos públicos:**
- `generate_study_file(metadata, output_path) -> Path`
- `validate_markdown_file(file_path) -> bool`
- `get_markdown_preview(metadata, lines=10) -> str`

**Métodos privados:**
- `_build_yaml_header(metadata) -> str`
- `_build_body_template() -> str`

**Formato de salida:**
```markdown
---
titulo: "Título del Video"
url: "https://..."
fecha_video: 2026-01-11
---

# 1. Introducción
# 2. Notas Cronológicas
# 3. Registro Visual
# 4. Síntesis Final
```

**Encoding:** Siempre UTF-8 explícito para soportar tildes y ñ.

**Manejo de errores:**
- `ValueError`: Metadatos incompletos
- `OSError`: Error al escribir archivo

---

### 4. StudyAssistantOrchestrator

**Ubicación:** `core/orchestrator.py`

**Responsabilidad:** Coordinación del flujo completo.

**Método principal:**
```python
prepare_study_environment(youtube_url, base_path=None) -> dict
```

**Flujo de ejecución:**
1. Validar URL
2. Extraer metadatos
3. Crear carpeta principal
4. Crear subcarpeta /img
5. Descargar subtítulos
6. Generar archivo Markdown
7. Validar estructura
8. Retornar resultado

**Estructura de retorno:**
```python
{
    'success': bool,              # True si todo fue exitoso
    'study_folder': str,          # Ruta a carpeta principal
    'img_folder': str,            # Ruta a subcarpeta /img
    'markdown_file': str,         # Ruta a archivo .md
    'subtitle_file': str | None,  # Ruta a .srt o None
    'metadata': dict,             # Metadatos del video
    'error': str | None           # Mensaje de error o None
}
```

**Logging:** Configurado en nivel INFO con formato timestamp.

---

### 5. FilenameSanitizer

**Ubicación:** `utils/sanitizer.py`

**Responsabilidad:** Sanitización de nombres para Windows.

**Función principal:**
```python
sanitize_filename(name, max_length=200, replacement='_') -> str
```

**Caracteres prohibidos en Windows:**
- `< > : " / \ | ? *`

**Procesamiento:**
1. Reemplazar caracteres prohibidos con `_`
2. Normalizar espacios múltiples
3. Eliminar espacios al inicio/final
4. Eliminar puntos al final
5. Limitar longitud a 200 caracteres
6. Retornar "untitled" si queda vacío

---

## Configuración Global

**Ubicación:** `config/settings.py`

### Variables configurables:

```python
# Rutas
DEFAULT_BASE_PATH = Path("./estudios")
IMG_SUBFOLDER_NAME = "img"

# Subtítulos
SUBTITLE_LANGUAGES = ['es', 'en']
SUBTITLE_FORMAT = 'srt'

# Archivos
MAX_FILENAME_LENGTH = 200

# Plantilla Markdown
MARKDOWN_TEMPLATE_BODY = """..."""

# Formato de fecha
DATE_FORMAT = "%Y-%m-%d"
```

---

## Integración con GUI

### Patrón Recomendado

```python
from core.orchestrator import StudyAssistantOrchestrator
import threading

class YouTubeStudyGUI:
    def __init__(self):
        self.orchestrator = StudyAssistantOrchestrator()
    
    def process_video_async(self, url):
        """Procesa video en thread separado para no bloquear UI."""
        thread = threading.Thread(
            target=self._process_video,
            args=(url,)
        )
        thread.start()
    
    def _process_video(self, url):
        """Lógica de procesamiento."""
        result = self.orchestrator.prepare_study_environment(url)
        
        # Actualizar UI en el thread principal
        self.update_ui(result)
    
    def update_ui(self, result):
        """Actualiza la interfaz con el resultado."""
        if result['success']:
            self.show_success(result)
        else:
            self.show_error(result['error'])
```

### Frameworks GUI Compatibles

- ✅ **Tkinter** (built-in, recomendado para simplicidad)
- ✅ **PyQt5/PyQt6** (profesional, muchas features)
- ✅ **Kivy** (multiplataforma, moderno)
- ✅ **CustomTkinter** (Tkinter con estilo moderno)
- ✅ **PySide6** (alternativa a PyQt)

---

## Testing

### Tests Manuales Recomendados

1. **Test de URL válida:**
   ```bash
   python main.py "https://www.youtube.com/watch?v=jNQXAC9IVRw"
   ```

2. **Test de URL inválida:**
   ```bash
   python main.py "https://www.ejemplo.com"
   ```

3. **Test con ruta personalizada:**
   ```bash
   python main.py "https://www.youtube.com/watch?v=jNQXAC9IVRw" -o ./test_output
   ```

4. **Test de caracteres especiales:**
   Usar un video con título que contenga: `¿Cómo funciona? | Tutorial: Parte 1/2`

### Casos de Prueba

| Caso | URL | Resultado Esperado |
|------|-----|-------------------|
| Video normal | URL válida | ✓ Carpeta + .md + .srt |
| Sin subtítulos | URL sin subs | ✓ Carpeta + .md, ⚠️ sin .srt |
| URL inválida | URL no-YouTube | ❌ Error de validación |
| Video privado | URL privada | ❌ Error de extracción |
| Título especial | Caracteres raros | ✓ Nombre sanitizado |

---

## Logging

### Niveles de Log

- **INFO**: Operaciones normales (carpeta creada, metadatos extraídos)
- **WARNING**: Situaciones no críticas (sin subtítulos, archivo ya existe)
- **ERROR**: Errores que impiden completar operación

### Formato de Log

```
2026-01-11 16:30:45 - core.orchestrator - INFO - Iniciando preparación de entorno
2026-01-11 16:30:46 - core.youtube_extractor - INFO - Extrayendo metadatos de: https://...
2026-01-11 16:30:48 - core.directory_manager - INFO - Carpeta de estudio creada: ./estudios/Video
```

---

## Extensibilidad

### Agregar Nuevos Idiomas de Subtítulos

Editar `config/settings.py`:
```python
SUBTITLE_LANGUAGES = ['es', 'en', 'fr', 'de']  # Agregar francés y alemán
```

### Personalizar Plantilla Markdown

Editar `config/settings.py`:
```python
MARKDOWN_TEMPLATE_BODY = """
# Mi Plantilla Personalizada
## Sección 1
## Sección 2
"""
```

### Agregar Nuevas Funcionalidades

Crear nueva clase en `core/` siguiendo el patrón:
```python
class NuevaFuncionalidad:
    def __init__(self):
        pass
    
    def metodo_principal(self, parametros):
        # Implementación
        pass
```

Integrar en `orchestrator.py`:
```python
from .nueva_funcionalidad import NuevaFuncionalidad

class StudyAssistantOrchestrator:
    def __init__(self):
        # ...
        self.nueva_funcionalidad = NuevaFuncionalidad()
```

---

## Limitaciones Conocidas

1. **Dependencia de yt-dlp**: Si YouTube cambia su API, yt-dlp necesita actualización.
2. **Subtítulos**: No todos los videos tienen subtítulos disponibles.
3. **Longitud de nombres**: Windows tiene límite de 260 caracteres para rutas completas.
4. **Sincronía**: Las operaciones son síncronas (bloquean hasta completar).

---

## Roadmap Futuro

- [ ] Soporte para playlists completas
- [ ] Descarga opcional del video
- [ ] Extracción automática de capturas clave
- [ ] Sistema de templates personalizables
- [ ] API REST para integración web
- [ ] Procesamiento asíncrono nativo
- [ ] Base de datos para historial de videos procesados
- [ ] Integración con servicios de IA para resúmenes automáticos

---

## Soporte y Contribuciones

Este módulo es parte del proyecto "Proyecto APU IA - Resumen de Videos U2".

Para reportar bugs o sugerir mejoras, contactar al equipo de desarrollo.
