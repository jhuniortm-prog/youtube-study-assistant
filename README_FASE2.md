# YouTube Study Assistant - Fase 2: Cerebro Digital

## 🎯 Descripción

Sistema completo de asistente de estudio para videos de YouTube con interfaz gráfica flotante "Cerebro Digital". Combina extracción automática de contenido (Fase 1) con herramientas de automatización de escritorio: OCR, reconocimiento de voz, capturas de pantalla y atajos globales.

---

## ✨ Características Principales

### Backend (Fase 1)
- ✅ Extracción automática de metadatos de YouTube
- ✅ Descarga de subtítulos en formato SRT
- ✅ Creación de estructura de carpetas organizada
- ✅ Generación de archivo Markdown maestro para notas

### GUI Cerebro Digital (Fase 2)
- ✅ **Interfaz flotante moderna** con CustomTkinter (Dark Mode)
- ✅ **OCR con calibración visual** para captura de timestamps
- ✅ **Reconocimiento de voz** para dictado de notas
- ✅ **Atajos globales** que funcionan en toda la aplicación
- ✅ **Capturas de pantalla inteligentes** con referencias automáticas
- ✅ **Smart Paste** para citas desde portapapeles

---

## 🚀 Instalación

### 1. Instalar Dependencias Python

```bash
pip install -r requirements.txt
```

### 2. Instalar Tesseract OCR y PyAudio (Windows)

**Opción A: Instalación Automática (Recomendado)**

```bash
python setup_dependencies.py
```

Este script:
- Descarga e instala Tesseract OCR automáticamente
- Descarga e instala PyAudio con wheels precompilados
- Configura todas las rutas necesarias

**Opción B: Instalación Manual**

**Tesseract OCR:**
1. Descarga: https://github.com/UB-Mannheim/tesseract/releases
2. Instala en `C:\Program Files\Tesseract-OCR`
3. Asegúrate de agregar a PATH

**PyAudio:**
1. Descarga wheel apropiado: https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio
2. Instala: `pip install PyAudio-0.2.11-cp3XX-cp3XX-win_amd64.whl`

### 3. Verificar Instalación

```bash
python verify_environment.py
```

Debe mostrar:
- ✓ Python compatible
- ✓ Tesseract OCR detectado
- ✓ PyAudio funcionando
- ✓ Micrófono disponible
- ✓ Todos los paquetes instalados

---

## 💻 Uso

### Iniciar la GUI

```bash
python main_gui.py
```

### Flujo de Trabajo

#### 1. **Preparar Estudio**
   - Ingresa URL de YouTube
   - Click en "📚 Nuevo Estudio"
   - Espera a que se cree la estructura de carpetas

#### 2. **Calibrar OCR** (Primera vez)
   - Click en "🎯 Calibrar OCR"
   - Dibuja un rectángulo sobre el timestamp del reproductor de video
   - La región se guarda automáticamente

#### 3. **Usar Atajos Globales**

Una vez activo el estudio, los siguientes atajos funcionan en toda la aplicación:

| Atajo | Función | Descripción |
|-------|---------|-------------|
| `Ctrl+Alt+N` | **Nota Rápida con OCR** | Captura timestamp del video, abre diálogo para escribir nota |
| `Ctrl+Alt+S` | **Captura Inteligente** | Captura pantalla completa, guarda en `/img`, inserta referencia en Markdown |
| `Ctrl+Alt+M` | **Dictado por Voz** | Graba voz, transcribe a texto, inserta en Markdown |
| `Ctrl+Alt+V` | **Smart Paste** | Pega contenido del portapapeles como cita en Markdown |

---

## 📁 Estructura del Proyecto

```
Resumen-de-videos-U2/
├── core/                          # Backend (Fase 1)
│   ├── orchestrator.py            # Coordinador principal
│   ├── youtube_extractor.py       # Extracción con yt-dlp
│   ├── markdown_generator.py      # Generación de .md
│   └── directory_manager.py       # Gestión de carpetas
│
├── utils/                         # Utilidades (Fase 2)
│   ├── ocr_manager.py             # OCR con Tesseract
│   ├── voice_manager.py           # Reconocimiento de voz
│   ├── screenshot_manager.py      # Capturas de pantalla
│   ├── hotkey_manager.py          # Atajos globales
│   └── sanitizer.py               # Sanitización de nombres
│
├── gui/                           # Interfaz Gráfica (Fase 2)
│   ├── __init__.py
│   └── cerebro_digital.py         # GUI principal
│
├── config/                        # Configuración
│   ├── settings.py                # Configuraciones globales
│   └── ocr_region.json            # Región OCR calibrada
│
├── main.py                        # CLI (Fase 1)
├── main_gui.py                    # GUI (Fase 2) ⭐
├── setup_dependencies.py          # Instalador de dependencias
├── verify_environment.py          # Verificador de entorno
├── requirements.txt               # Dependencias Python
└── README_FASE2.md               # Este archivo
```

---

## 🎨 Capturas de Pantalla

### Panel de Configuración Inicial
```
┌─────────────────────────────────┐
│  🧠 Cerebro Digital             │
├─────────────────────────────────┤
│  URL de YouTube:                │
│  [___________________________]  │
│  [  📚 Nuevo Estudio  ]         │
│                                 │
│  Calibración OCR:               │
│  [  🎯 Calibrar OCR  ]          │
│  Estado: ✅ Calibrado           │
└─────────────────────────────────┘
```

### Panel de Estudio Activo
```
┌─────────────────────────────────┐
│  📚 Título del Video...         │
├─────────────────────────────────┤
│  ⌨️ Atajos Activos:             │
│  • Ctrl+Alt+N - Nota Rápida     │
│  • Ctrl+Alt+S - Captura         │
│  • Ctrl+Alt+M - Dictado         │
│  • Ctrl+Alt+V - Smart Paste     │
│                                 │
│  [  📝 Abrir Markdown  ]        │
│  [  📁 Abrir Carpeta  ]         │
│  [  🏁 Finalizar Estudio  ]     │
│                                 │
│  ✅ Atajos globales activos     │
└─────────────────────────────────┘
```

---

## 🔧 Configuración Avanzada

### Personalizar Atajos

Edita `config/settings.py`:

```python
HOTKEYS = {
    'nota_rapida': {'ctrl_l', 'alt_l', 'n'},
    'captura': {'ctrl_l', 'alt_l', 's'},
    'dictado': {'ctrl_l', 'alt_l', 'm'},
    'smart_paste': {'ctrl_l', 'alt_l', 'v'}
}
```

### Personalizar Ventana

```python
GUI_WINDOW_SIZE = (400, 600)
GUI_OPACITY = 0.95
GUI_ALWAYS_ON_TOP = True
GUI_THEME = "dark-blue"  # "blue", "green", "dark-blue"
```

### Configurar Idioma de Voz

```python
VOICE_LANGUAGE = 'es-ES'  # 'en-US', 'fr-FR', etc.
```

---

## 📝 Formato del Markdown Generado

```markdown
---
titulo: "Título del Video"
url: "https://www.youtube.com/watch?v=..."
fecha_video: 2026-01-12
---

# 1. Introducción

# 2. Notas Cronológicas
- **[[12:45]] Concepto importante:** Explicación del concepto...
- **[[15:30]] Ejemplo práctico:** Demostración de...

> Texto pegado con Smart Paste

Texto transcrito con dictado por voz.

# 3. Registro Visual
![Captura](img/captura_20260112_090000.png)
![Captura](img/captura_20260112_091500.png)

# 4. Síntesis Final
```

---

## 🐛 Solución de Problemas

### Tesseract no encontrado

**Error:** `TesseractNotFoundError`

**Solución:**
```bash
python setup_dependencies.py
```

O instala manualmente y verifica con:
```bash
python verify_environment.py
```

### PyAudio no funciona

**Error:** `ModuleNotFoundError: No module named 'pyaudio'`

**Solución:**
```bash
python setup_dependencies.py
```

El script descargará el wheel apropiado para tu versión de Python.

### Micrófono no detectado

**Error:** `MicrophoneNotFoundError`

**Solución:**
1. Verifica que el micrófono esté conectado
2. Verifica permisos de micrófono en Windows
3. Ejecuta: `python verify_environment.py`

### OCR no lee timestamps correctamente

**Solución:**
1. Recalibra la región OCR
2. Asegúrate de que el timestamp sea visible y claro
3. Usa un reproductor con contraste alto (fondo oscuro, texto claro)

### Atajos globales no funcionan

**Solución:**
1. Verifica que el estudio esté activo
2. Algunas aplicaciones bloquean atajos globales (ej: juegos en pantalla completa)
3. Intenta con combinaciones diferentes en `config/settings.py`

---

## 🏗️ Arquitectura Técnica

### Threading

```
┌─────────────────────────────────┐
│   Thread Principal (GUI)        │
│   - CustomTkinter event loop    │
│   - Actualización de UI         │
│   - Procesamiento de queue      │
└──────────┬──────────────────────┘
           │
           ├─→ Thread: Hotkey Listener
           │   - pynput.keyboard.Listener
           │   - Detecta combinaciones
           │   - Queue thread-safe
           │
           ├─→ Thread: Voice Recording
           │   - SpeechRecognition
           │   - Grabación de audio
           │   - Transcripción
           │
           └─→ Thread: OCR Processing
               - Captura con mss
               - Procesamiento pytesseract
               - Extracción de texto
```

### Comunicación Thread-Safe

```python
# En HotkeyManager (thread secundario)
def on_hotkey_detected(hotkey_name):
    event_queue.put(('hotkey', hotkey_name))

# En CerebroDigitalGUI (thread principal)
def _process_queue(self):
    event = self.event_queue.get_nowait()
    self.handle_event(event)
    self.after(100, self._process_queue)
```

---

## 📚 Dependencias

### Python Packages
- **customtkinter** - Interfaz gráfica moderna
- **pytesseract** - OCR
- **mss** - Capturas de pantalla
- **opencv-python** - Procesamiento de imágenes
- **SpeechRecognition** - Reconocimiento de voz
- **PyAudio** - Captura de audio
- **pynput** - Atajos globales
- **pyperclip** - Gestión de portapapeles
- **yt-dlp** - Extracción de YouTube

### External Dependencies
- **Tesseract OCR** - Motor de OCR
- **Micrófono** - Para reconocimiento de voz

---

## 🔮 Roadmap Futuro

- [ ] Soporte para múltiples monitores en OCR
- [ ] Exportación a PDF con imágenes embebidas
- [ ] Sincronización con Obsidian/Notion
- [ ] Detección automática de timestamps sin OCR
- [ ] Soporte para playlists
- [ ] Temas personalizables
- [ ] Atajos configurables desde GUI
- [ ] Búsqueda en notas

---

## 📄 Licencia

Este proyecto es parte del sistema "Proyecto APU IA".

---

## 👤 Autor

Desarrollado como sistema completo de asistente de estudio para YouTube.

**Fase 1 (Backend):** Completada ✅  
**Fase 2 (GUI Cerebro Digital):** Completada ✅

---

## 🆘 Soporte

Para problemas o preguntas:

1. Ejecuta `python verify_environment.py` para diagnóstico
2. Revisa el archivo `cerebro_digital.log` para errores
3. Consulta la sección "Solución de Problemas" arriba

---

**¡Disfruta estudiando con el Cerebro Digital! 🧠✨**
