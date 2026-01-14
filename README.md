# YouTube Study Assistant - Backend Module

Sistema automatizado para preparar entornos de estudio a partir de videos de YouTube.

## 📋 Características

- ✅ Extracción automática de metadatos (título, canal, fecha)
- ✅ Descarga de subtítulos en formato `.srt`
- ✅ Creación de estructura de carpetas organizada
- ✅ Generación de archivo Markdown maestro para notas
- ✅ Sanitización de nombres compatible con Windows
- ✅ Arquitectura preparada para integración con GUI

## 🏗️ Estructura del Proyecto

```
Resumen-de-videos-U2/
├── core/
│   ├── __init__.py
│   ├── directory_manager.py    # Gestión de carpetas
│   ├── youtube_extractor.py    # Extracción con yt-dlp
│   ├── markdown_generator.py   # Generación de .md
│   └── orchestrator.py          # Coordinador principal
├── utils/
│   ├── __init__.py
│   └── sanitizer.py             # Sanitización de nombres
├── config/
│   ├── __init__.py
│   └── settings.py              # Configuraciones globales
├── main.py                      # Punto de entrada CLI
├── requirements.txt             # Dependencias
└── README.md                    # Este archivo
```

## 🚀 Instalación

### 1. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 2. Verificar instalación

```bash
python -c "import yt_dlp; print('yt-dlp instalado correctamente')"
```

## 💻 Uso

### Uso básico (CLI)

```bash
python main.py "https://www.youtube.com/watch?v=VIDEO_ID"
```

### Especificar carpeta de salida

```bash
python main.py "https://www.youtube.com/watch?v=VIDEO_ID" --output ./mis_estudios
```

### Modo verbose

```bash
python main.py "https://www.youtube.com/watch?v=VIDEO_ID" --verbose
```

## 📁 Estructura Generada

Al procesar un video, se crea la siguiente estructura:

```
estudios/
└── Nombre del Video/
    ├── img/                    # Carpeta para capturas
    ├── Nombre del Video.md     # Archivo maestro de notas
    └── Nombre del Video.es.srt # Subtítulos (si disponibles)
```

## 📝 Formato del Archivo Markdown

El archivo `.md` generado incluye:

```markdown
---
titulo: "Título del Video"
url: "https://www.youtube.com/watch?v=..."
fecha_video: 2026-01-11
---

# 1. Introducción

# 2. Notas Cronológicas
<!-- Formato: - **[[MM:SS]] Título:** Nota -->

# 3. Registro Visual
<!-- Capturas referenciadas aquí -->

# 4. Síntesis Final
```

## 🔧 Integración con GUI

### Ejemplo con Tkinter

```python
from core.orchestrator import StudyAssistantOrchestrator

class YouTubeStudyGUI:
    def __init__(self):
        self.orchestrator = StudyAssistantOrchestrator()
    
    def process_video(self, url):
        result = self.orchestrator.prepare_study_environment(url)
        
        if result['success']:
            print(f"✓ Carpeta creada: {result['study_folder']}")
        else:
            print(f"❌ Error: {result['error']}")
```

## 🎯 API Principal

### `StudyAssistantOrchestrator.prepare_study_environment()`

**Parámetros:**
- `youtube_url` (str): URL del video de YouTube
- `base_path` (str, opcional): Ruta base para crear carpetas

**Retorna:**
```python
{
    'success': bool,
    'study_folder': str,
    'img_folder': str,
    'markdown_file': str,
    'subtitle_file': str or None,
    'metadata': dict,
    'error': str or None
}
```

## ⚙️ Configuración

Edita `config/settings.py` para personalizar:

- `DEFAULT_BASE_PATH`: Carpeta base por defecto
- `SUBTITLE_LANGUAGES`: Idiomas de subtítulos preferidos
- `MAX_FILENAME_LENGTH`: Longitud máxima de nombres
- `MARKDOWN_TEMPLATE_BODY`: Plantilla del archivo .md

## 🐛 Manejo de Errores

El sistema maneja gracefully los siguientes casos:

- ✅ URL inválida
- ✅ Video privado o eliminado
- ✅ Sin subtítulos disponibles
- ✅ Problemas de permisos de escritura
- ✅ Caracteres especiales en títulos

## 📦 Dependencias

- **yt-dlp**: Extracción de contenido de YouTube
- **pathlib**: Manejo de rutas (built-in)
- **logging**: Sistema de logs (built-in)
- **re**: Expresiones regulares (built-in)

## 🔮 Próximos Pasos

- [ ] Implementar interfaz gráfica (GUI)
- [ ] Agregar soporte para playlists
- [ ] Implementar descarga opcional de video
- [ ] Agregar extracción automática de capturas clave
- [ ] Implementar sistema de templates personalizables

## 📄 Licencia

Este proyecto es parte del sistema "Proyecto APU IA".

## 👤 Autor

Desarrollado como módulo backend para YouTube Study Assistant.

---

**Nota:** Este es el módulo backend. La interfaz gráfica se desarrollará en una fase posterior.
