"""
Gestor de OCR para captura y extracción de timestamps.
Maneja calibración de región y procesamiento con Tesseract.

VERSIÓN FINAL: Fix definitivo para TclError con protección GC reforzada
- Crea PhotoImage inmediatamente en __init__ con root.update()
- Mantiene referencias fuertes a todos los objetos Tk
- Delay de 2 segundos para preparación del usuario
"""

import os
import re
import json
import logging
import time
from pathlib import Path
from typing import Optional, Tuple, Dict
import tkinter as tk
from tkinter import messagebox

try:
    import pytesseract
    from PIL import Image, ImageTk
    import mss
    import cv2
    import numpy as np
except ImportError as e:
    raise ImportError(f"Dependencias faltantes para OCR: {e}")


logger = logging.getLogger(__name__)


class OCRError(Exception):
    """Excepción base para errores de OCR."""
    pass


class TesseractNotFoundError(OCRError):
    """Tesseract no está instalado o no se encuentra."""
    pass


class CalibrationError(OCRError):
    """Error en la calibración de región."""
    pass


class OCRExtractionError(OCRError):
    """Error al extraer texto con OCR."""
    pass


class OCRManager:
    """Gestiona la calibración y procesamiento OCR."""
    
    TESSERACT_PATHS = [
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        r"C:\Tesseract-OCR\tesseract.exe"
    ]
    
    def __init__(self, config_file: Optional[Path] = None):
        """
        Inicializa el gestor de OCR.
        
        Args:
            config_file: Ruta al archivo de configuración de región
        """
        self.config_file = config_file or Path(__file__).parent.parent / 'config' / 'ocr_region.json'
        self.region = None
        
        # Configurar ruta de Tesseract
        self._configure_tesseract()
        
        # Cargar región calibrada si existe
        self._load_region()
    
    def _configure_tesseract(self):
        """Configura la ruta de Tesseract automáticamente."""
        # Intentar usar tesseract del PATH primero
        try:
            pytesseract.get_tesseract_version()
            logger.info("Tesseract encontrado en PATH")
            return
        except pytesseract.TesseractNotFoundError:
            pass
        
        # Buscar en rutas comunes de Windows
        for path in self.TESSERACT_PATHS:
            if os.path.exists(path):
                pytesseract.pytesseract.tesseract_cmd = path
                logger.info(f"Tesseract configurado: {path}")
                
                # Verificar que funciona
                try:
                    pytesseract.get_tesseract_version()
                    return
                except Exception as e:
                    logger.warning(f"Tesseract en {path} no funciona: {e}")
                    continue
        
        # No se encontró Tesseract
        raise TesseractNotFoundError(
            "Tesseract OCR no encontrado. "
            "Ejecuta 'python setup_dependencies.py' para instalarlo."
        )
    
    def _load_region(self):
        """Carga región calibrada desde archivo."""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.region = {
                        'x': data['x'],
                        'y': data['y'],
                        'width': data['width'],
                        'height': data['height']
                    }
                    logger.info(f"Región OCR cargada: {self.region}")
            except Exception as e:
                logger.warning(f"Error al cargar región OCR: {e}")
    
    def _save_region(self, region: Dict):
        """Guarda región calibrada en archivo."""
        from datetime import datetime
        
        self.config_file.parent.mkdir(parents=True, exist_ok=True)
        
        data = {
            'x': region['x'],
            'y': region['y'],
            'width': region['width'],
            'height': region['height'],
            'calibrated_at': datetime.now().isoformat()
        }
        
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2)
        
        self.region = region
        logger.info(f"Región OCR guardada: {region}")
    
    def calibrate_region_with_delay(self, callback, delay_seconds: int = 2):
        """
        Calibración con delay para evitar pérdida de foco.
        
        FLUJO MEJORADO:
        1. Espera 2 segundos para que el usuario prepare el video
        2. Toma captura de pantalla completa (screenshot estático)
        3. Crea ventana de pantalla completa con esa imagen
        4. Permite al usuario dibujar el rectángulo sobre la imagen estática
        5. Cierra la ventana y guarda las coordenadas
        
        Args:
            callback: Función a llamar con la región seleccionada
            delay_seconds: Segundos de espera antes de capturar (default: 2)
        """
        logger.info(f"Iniciando calibración con delay de {delay_seconds}s")
        
        try:
            # Paso 1: Esperar delay
            logger.info(f"Esperando {delay_seconds} segundos...")
            time.sleep(delay_seconds)
            
            # Paso 2: Capturar pantalla completa
            logger.info("Capturando pantalla completa...")
            with mss.mss() as sct:
                # Capturar monitor principal
                monitor = sct.monitors[1]  # Monitor 1 (principal)
                screenshot = sct.grab(monitor)
                
                # Convertir a imagen PIL
                screenshot_img = Image.frombytes(
                    'RGB',
                    screenshot.size,
                    screenshot.rgb
                )
            
            logger.info(f"Captura tomada: {screenshot_img.size}")
            
            # Paso 3-5: Crear ventana de calibración con imagen estática
            calibration_window = CalibrationWindowWithDelay(
                screenshot_img,
                callback=lambda region: self._on_calibration_complete(region, callback)
            )
            calibration_window.start()
            
        except Exception as e:
            logger.error(f"Error en calibración con delay: {e}")
            raise CalibrationError(f"Error al calibrar región: {e}")
    
    def calibrate_region(self, callback):
        """
        Método de calibración original (mantener para compatibilidad).
        Ahora redirige a calibrate_region_with_delay.
        
        Args:
            callback: Función a llamar con la región seleccionada
        """
        logger.info("Usando calibración con delay (método mejorado)")
        self.calibrate_region_with_delay(callback, delay_seconds=2)
    
    def _on_calibration_complete(self, region: Dict, callback):
        """Maneja la finalización de calibración."""
        if region:
            self._save_region(region)
            callback(region)
        else:
            logger.warning("Calibración cancelada")
            callback(None)
    
    def capture_and_extract(self, region: Optional[Dict] = None) -> Optional[str]:
        """
        Captura región y extrae texto con OCR.
        
        Args:
            region: Región a capturar (usa calibrada si es None)
        
        Returns:
            Texto extraído o None si falla
        """
        region = region or self.region
        
        if not region:
            raise CalibrationError(
                "No hay región calibrada. "
                "Ejecuta calibrate_region() primero."
            )
        
        try:
            # Capturar región con mss
            with mss.mss() as sct:
                monitor = {
                    "top": region['y'],
                    "left": region['x'],
                    "width": region['width'],
                    "height": region['height']
                }
                
                screenshot = sct.grab(monitor)
                
                # Convertir a imagen PIL
                img = Image.frombytes('RGB', screenshot.size, screenshot.rgb)
                
                # Preprocesar imagen para mejor OCR
                img_processed = self._preprocess_image(img)
                
                # Extraer texto con Tesseract
                # --psm 7: Tratar como línea única
                # --oem 3: Usar LSTM OCR Engine
                config = '--psm 7 --oem 3 -c tessedit_char_whitelist=0123456789:'
                text = pytesseract.image_to_string(img_processed, config=config)
                
                text = text.strip()
                logger.info(f"Texto OCR extraído: '{text}'")
                
                return text if text else None
                
        except Exception as e:
            logger.error(f"Error en captura OCR: {e}")
            raise OCRExtractionError(f"Error al extraer texto: {e}")
    
    def _preprocess_image(self, img: Image.Image) -> Image.Image:
        """
        Preprocesa imagen para mejorar OCR.
        
        Args:
            img: Imagen PIL original
        
        Returns:
            Imagen procesada
        """
        # Convertir a numpy array
        img_np = np.array(img)
        
        # Convertir a escala de grises
        gray = cv2.cvtColor(img_np, cv2.COLOR_RGB2GRAY)
        
        # Aumentar contraste
        gray = cv2.convertScaleAbs(gray, alpha=1.5, beta=0)
        
        # Aplicar threshold adaptativo
        thresh = cv2.adaptiveThreshold(
            gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
            cv2.THRESH_BINARY, 11, 2
        )
        
        # Denoise
        denoised = cv2.fastNlMeansDenoising(thresh)
        
        # Aumentar tamaño para mejor OCR (escalar 2x)
        height, width = denoised.shape
        resized = cv2.resize(denoised, (width * 2, height * 2), interpolation=cv2.INTER_CUBIC)
        
        # Convertir de vuelta a PIL
        return Image.fromarray(resized)
    
    def parse_timestamp(self, text: str) -> Optional[str]:
        """
        Extrae timestamp del texto OCR.
        
        Args:
            text: Texto extraído con OCR
        
        Returns:
            Timestamp formateado (MM:SS o HH:MM:SS) o None
        """
        if not text:
            return None
        
        # Patrones para timestamps
        patterns = [
            r'(\d{1,2}):(\d{2}):(\d{2})',  # HH:MM:SS
            r'(\d{1,2}):(\d{2})',           # MM:SS
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                groups = match.groups()
                
                if len(groups) == 3:
                    # HH:MM:SS
                    h, m, s = groups
                    return f"{int(h):02d}:{int(m):02d}:{int(s):02d}"
                elif len(groups) == 2:
                    # MM:SS
                    m, s = groups
                    return f"{int(m):02d}:{int(s):02d}"
        
        logger.warning(f"No se pudo parsear timestamp de: '{text}'")
        return None
    
    def is_calibrated(self) -> bool:
        """Verifica si hay región calibrada."""
        return self.region is not None


class CalibrationWindowWithDelay:
    """
    Ventana de calibración con imagen estática.
    
    FIX DEFINITIVO PARA TclError:
    - Crea root PRIMERO en start()
    - Fuerza root.update() para inicializar Tk completamente
    - Crea PhotoImage DESPUÉS de update() con referencia fuerte
    - Mantiene TODAS las referencias en self para evitar GC
    """
    
    def __init__(self, screenshot_img: Image.Image, callback):
        """
        Inicializa ventana de calibración con imagen estática.
        
        Args:
            screenshot_img: Imagen PIL de la captura de pantalla
            callback: Función a llamar con región seleccionada
        """
        self.screenshot_img = screenshot_img  # Mantener PIL image
        self.callback = callback
        
        # Variables de instancia para evitar GC
        self.root = None
        self.canvas = None
        self.tk_image = None  # Se creará en start() DESPUÉS de root.update()
        
        self.start_x = None
        self.start_y = None
        self.rect = None
        self.region = None
    
    def start(self):
        """Inicia la ventana de calibración con protección GC reforzada."""
        try:
            # PASO 1: Crear root window PRIMERO
            self.root = tk.Tk()
            self.root.attributes('-fullscreen', True)
            self.root.attributes('-topmost', True)
            
            # PASO 2: CRÍTICO - Forzar inicialización completa de Tk
            # Esto asegura que el sistema de ventanas esté listo
            self.root.update_idletasks()
            self.root.update()
            
            logger.info("Tk root window inicializado y actualizado")
            
            # PASO 3: AHORA crear PhotoImage con referencia fuerte
            # La imagen se crea DESPUÉS de que Tk está completamente inicializado
            try:
                self.tk_image = ImageTk.PhotoImage(self.screenshot_img)
                logger.info(f"PhotoImage creado exitosamente: {type(self.tk_image)}")
            except Exception as e:
                logger.error(f"Error al crear PhotoImage: {e}")
                self.root.destroy()
                raise
            
            # PASO 4: Crear canvas
            self.canvas = tk.Canvas(
                self.root,
                highlightthickness=0,
                cursor='cross'
            )
            self.canvas.pack(fill=tk.BOTH, expand=True)
            
            # PASO 5: Mostrar imagen usando la referencia guardada en self
            # La imagen persiste porque self.tk_image mantiene la referencia
            self.canvas.create_image(0, 0, image=self.tk_image, anchor=tk.NW)
            
            logger.info("Imagen mostrada en canvas correctamente")
            
            # Overlay semi-transparente para instrucciones
            overlay_bg = self.canvas.create_rectangle(
                0, 0,
                self.root.winfo_screenwidth(),
                100,
                fill='black',
                stipple='gray50'
            )
            
            # Instrucciones
            self.canvas.create_text(
                self.root.winfo_screenwidth() // 2,
                50,
                text="Dibuja un rectángulo sobre el TIMESTAMP del video\nPresiona ESC para cancelar",
                fill='yellow',
                font=('Arial', 16, 'bold'),
                justify=tk.CENTER
            )
            
            # Bindings
            self.canvas.bind('<Button-1>', self.on_mouse_down)
            self.canvas.bind('<B1-Motion>', self.on_mouse_drag)
            self.canvas.bind('<ButtonRelease-1>', self.on_mouse_up)
            self.root.bind('<Escape>', self.on_cancel)
            
            # Iniciar loop
            self.root.mainloop()
            
        except Exception as e:
            logger.error(f"Error crítico en start(): {e}")
            if self.root:
                try:
                    self.root.destroy()
                except:
                    pass
            raise
    
    def on_mouse_down(self, event):
        """Maneja inicio de selección."""
        self.start_x = event.x
        self.start_y = event.y
        
        if self.rect:
            self.canvas.delete(self.rect)
        
        self.rect = self.canvas.create_rectangle(
            self.start_x, self.start_y, self.start_x, self.start_y,
            outline='red', width=3
        )
    
    def on_mouse_drag(self, event):
        """Maneja arrastre de selección."""
        if self.rect:
            self.canvas.coords(
                self.rect,
                self.start_x, self.start_y,
                event.x, event.y
            )
    
    def on_mouse_up(self, event):
        """Maneja fin de selección."""
        end_x = event.x
        end_y = event.y
        
        # Calcular región
        x = min(self.start_x, end_x)
        y = min(self.start_y, end_y)
        width = abs(end_x - self.start_x)
        height = abs(end_y - self.start_y)
        
        # Validar tamaño mínimo
        if width < 50 or height < 20:
            messagebox.showwarning(
                "Región muy pequeña",
                "Dibuja una región más grande que cubra el timestamp completo"
            )
            return
        
        self.region = {
            'x': x,
            'y': y,
            'width': width,
            'height': height
        }
        
        self.root.destroy()
        self.callback(self.region)
    
    def on_cancel(self, event):
        """Cancela calibración."""
        self.root.destroy()
        self.callback(None)


# Mantener clase original para compatibilidad
class CalibrationWindow:
    """Ventana overlay para calibración de región OCR (método original)."""
    
    def __init__(self, callback):
        """
        Inicializa ventana de calibración.
        
        Args:
            callback: Función a llamar con región seleccionada
        """
        self.callback = callback
        self.root = None
        self.canvas = None
        self.start_x = None
        self.start_y = None
        self.rect = None
        self.region = None
    
    def start(self):
        """Inicia la ventana de calibración."""
        self.root = tk.Tk()
        self.root.attributes('-fullscreen', True)
        self.root.attributes('-alpha', 0.3)
        self.root.attributes('-topmost', True)
        
        # Canvas para dibujar
        self.canvas = tk.Canvas(
            self.root, 
            bg='black', 
            highlightthickness=0,
            cursor='cross'
        )
        self.canvas.pack(fill=tk.BOTH, expand=True)
        
        # Instrucciones
        self.canvas.create_text(
            self.root.winfo_screenwidth() // 2,
            50,
            text="Dibuja un rectángulo sobre el timestamp del video\nPresiona ESC para cancelar",
            fill='white',
            font=('Arial', 16, 'bold'),
            justify=tk.CENTER
        )
        
        # Bindings
        self.canvas.bind('<Button-1>', self.on_mouse_down)
        self.canvas.bind('<B1-Motion>', self.on_mouse_drag)
        self.canvas.bind('<ButtonRelease-1>', self.on_mouse_up)
        self.root.bind('<Escape>', self.on_cancel)
        
        self.root.mainloop()
    
    def on_mouse_down(self, event):
        """Maneja inicio de selección."""
        self.start_x = event.x
        self.start_y = event.y
        
        if self.rect:
            self.canvas.delete(self.rect)
        
        self.rect = self.canvas.create_rectangle(
            self.start_x, self.start_y, self.start_x, self.start_y,
            outline='red', width=3
        )
    
    def on_mouse_drag(self, event):
        """Maneja arrastre de selección."""
        if self.rect:
            self.canvas.coords(
                self.rect,
                self.start_x, self.start_y,
                event.x, event.y
            )
    
    def on_mouse_up(self, event):
        """Maneja fin de selección."""
        end_x = event.x
        end_y = event.y
        
        # Calcular región
        x = min(self.start_x, end_x)
        y = min(self.start_y, end_y)
        width = abs(end_x - self.start_x)
        height = abs(end_y - self.start_y)
        
        # Validar tamaño mínimo
        if width < 50 or height < 20:
            messagebox.showwarning(
                "Región muy pequeña",
                "Dibuja una región más grande que cubra el timestamp completo"
            )
            return
        
        self.region = {
            'x': x,
            'y': y,
            'width': width,
            'height': height
        }
        
        self.root.destroy()
        self.callback(self.region)
    
    def on_cancel(self, event):
        """Cancela calibración."""
        self.root.destroy()
        self.callback(None)
