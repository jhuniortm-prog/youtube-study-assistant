# 🚀 Inicio Rápido - Cerebro Digital

## ⚡ Instalación en 3 Pasos

### 1️⃣ Instalar Dependencias Python
```bash
pip install -r requirements.txt
```

### 2️⃣ Instalar Tesseract OCR y PyAudio
```bash
python setup_dependencies.py
```
Este script:
- ✅ Descarga e instala Tesseract OCR automáticamente
- ✅ Descarga e instala PyAudio con wheels precompilados
- ✅ Configura todas las rutas necesarias

### 3️⃣ Verificar Instalación
```bash
python verify_environment.py
```
Debe mostrar:
```
✓ Python:      ✓ OK
✓ Tesseract:   ✓ OK
✓ PyAudio:     ✓ OK
✓ Micrófono:   ✓ OK
```

---

## 🎮 Uso Básico

### Iniciar la Aplicación
```bash
python main_gui.py
```

### Primera Vez: Calibrar OCR

1. Abre un video de YouTube en tu navegador
2. En Cerebro Digital, click en **"🎯 Calibrar OCR"**
3. Dibuja un rectángulo sobre el timestamp del reproductor
4. ¡Listo! La región se guarda automáticamente

### Crear un Estudio

1. Copia la URL del video de YouTube
2. Pégala en el campo "URL de YouTube"
3. Click en **"📚 Nuevo Estudio"**
4. Espera a que se cree la estructura de carpetas

### Usar Atajos Globales

Una vez activo el estudio, usa estos atajos **en cualquier aplicación**:

| Atajo | Acción |
|-------|--------|
| `Ctrl+Alt+N` | 📝 Nota rápida con timestamp OCR |
| `Ctrl+Alt+S` | 📸 Captura de pantalla |
| `Ctrl+Alt+M` | 🎤 Dictado por voz |
| `Ctrl+Alt+V` | 📋 Pegar como cita |

---

## 📖 Ejemplo de Flujo Completo

### Escenario: Estudiando un video de programación

1. **Preparar:**
   ```bash
   python main_gui.py
   ```

2. **Crear estudio:**
   - URL: `https://www.youtube.com/watch?v=ejemplo`
   - Click "Nuevo Estudio"

3. **Durante el video:**
   - Minuto 5:30 - Concepto importante
     - Presiona `Ctrl+Alt+N`
     - Escribe: "Título: Patrón Observer"
     - Escribe: "Explicación del patrón de diseño..."
   
   - Minuto 8:15 - Diagrama interesante
     - Presiona `Ctrl+Alt+S`
     - Captura guardada automáticamente
   
   - Minuto 12:00 - Quieres dictar una idea
     - Presiona `Ctrl+Alt+M`
     - Habla: "Este patrón es útil para..."
     - Texto insertado automáticamente

4. **Resultado en Markdown:**
   ```markdown
   # 2. Notas Cronológicas
   - **[[05:30]] Patrón Observer:** Explicación del patrón de diseño...
   - **[[08:15]]** ![Captura](img/captura_20260112_090815.png)
   - **[[12:00]]** Este patrón es útil para...
   ```

---

## 🆘 Problemas Comunes

### ❌ "Tesseract no encontrado"
**Solución:**
```bash
python setup_dependencies.py
```

### ❌ "PyAudio no funciona"
**Solución:**
```bash
python setup_dependencies.py
```

### ❌ "Micrófono no detectado"
**Solución:**
1. Verifica que el micrófono esté conectado
2. Verifica permisos en Windows (Configuración → Privacidad → Micrófono)

### ❌ "OCR no lee el timestamp"
**Solución:**
1. Recalibra: Click en "Calibrar OCR"
2. Asegúrate de que el timestamp sea visible y claro
3. Usa modo teatro o pantalla completa en YouTube

---

## 📁 ¿Dónde están mis archivos?

Después de crear un estudio, encontrarás:

```
estudios/
└── Nombre del Video/
    ├── img/                          # Tus capturas
    │   ├── captura_20260112_090815.png
    │   └── captura_20260112_091200.png
    ├── Nombre del Video.md           # Tus notas ⭐
    └── Nombre del Video.es.srt       # Subtítulos
```

---

## 🎯 Consejos Pro

### Para mejor OCR:
- ✅ Usa modo teatro o pantalla completa en YouTube
- ✅ Asegúrate de que el timestamp tenga buen contraste
- ✅ Calibra con el video pausado para mayor precisión

### Para mejor reconocimiento de voz:
- ✅ Habla claro y a velocidad normal
- ✅ Reduce ruido de fondo
- ✅ Usa un micrófono de calidad si es posible

### Para organización:
- ✅ Usa títulos descriptivos en las notas
- ✅ Captura diagramas y gráficos importantes
- ✅ Revisa y edita el Markdown después del estudio

---

## 🔗 Más Información

- **Documentación completa:** `README_FASE2.md`
- **Detalles técnicos:** `IMPLEMENTACION_FASE2.md`
- **Logs de errores:** `cerebro_digital.log`

---

**¡Listo para estudiar! 🧠✨**

Ejecuta `python main_gui.py` y comienza a usar el Cerebro Digital.
