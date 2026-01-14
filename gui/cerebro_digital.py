"""
Interfaz gráfica principal "Cerebro Digital".
Ventana flotante para YouTube Study Assistant con atajos globales.

VERSIÓN MEJORADA:
- Calibración OCR con delay (minimiza ventana, espera 2s, calibra, restaura)
- Smart Paste inserta al final en "Síntesis Final" (sin timestamp)
"""

import logging
import queue
import threading
import time
from pathlib import Path
from typing import Optional
from tkinter import messagebox, simpledialog

try:
    import customtkinter as ctk
    import pyperclip
except ImportError:
    raise ImportError(
        "Dependencias faltantes para GUI. "
        "Ejecuta: pip install customtkinter pyperclip"
    )

from core.orchestrator import StudyAssistantOrchestrator
from utils.ocr_manager import OCRManager, OCRError
from utils.voice_manager import VoiceManager, VoiceError
from utils.screenshot_manager import ScreenshotManager
from utils.hotkey_manager import HotkeyManager
from config.settings import (
    GUI_WINDOW_SIZE, GUI_OPACITY, GUI_ALWAYS_ON_TOP,
    GUI_THEME, GUI_APPEARANCE_MODE, HOTKEYS, HOTKEY_NAMES
)


logger = logging.getLogger(__name__)


class CerebroDigitalGUI(ctk.CTk):
    """Ventana principal del Cerebro Digital."""
    
    def __init__(self):
        """Inicializa la GUI."""
        super().__init__()
        
        # Configurar tema
        ctk.set_appearance_mode(GUI_APPEARANCE_MODE)
        ctk.set_default_color_theme(GUI_THEME)
        
        # Estado de la aplicación
        self.study_folder = None
        self.markdown_file = None
        self.is_study_active = False
        
        # Inicializar componentes backend
        self.orchestrator = StudyAssistantOrchestrator()
        
        # Inicializar managers
        try:
            self.ocr_manager = OCRManager()
        except Exception as e:
            logger.warning(f"OCR Manager no disponible: {e}")
            self.ocr_manager = None
        
        try:
            self.voice_manager = VoiceManager()
        except Exception as e:
            logger.warning(f"Voice Manager no disponible: {e}")
            self.voice_manager = None
        
        self.screenshot_manager = ScreenshotManager()
        self.hotkey_manager = HotkeyManager()
        
        # Queue para comunicación thread-safe
        self.event_queue = queue.Queue()
        
        # Configurar ventana
        self._setup_window()
        
        # Crear UI
        self._create_widgets()
        
        # Iniciar procesamiento de eventos
        self.after(100, self._process_queue)
        
        logger.info("CerebroDigitalGUI inicializado")
    
    def _setup_window(self):
        """Configura propiedades de la ventana."""
        self.title("🧠 Cerebro Digital")
        self.geometry(f"{GUI_WINDOW_SIZE[0]}x{GUI_WINDOW_SIZE[1]}")
        
        # Always on top
        if GUI_ALWAYS_ON_TOP:
            self.attributes('-topmost', True)
        
        # Opacidad (solo funciona en algunos sistemas)
        try:
            self.attributes('-alpha', GUI_OPACITY)
        except:
            pass
        
        # Centrar ventana
        self._center_window()
        
        # Protocolo de cierre
        self.protocol("WM_DELETE_WINDOW", self._on_closing)
    
    def _center_window(self):
        """Centra la ventana en la pantalla."""
        self.update_idletasks()
        
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        
        self.geometry(f'{width}x{height}+{x}+{y}')
    
    def _create_widgets(self):
        """Crea los widgets de la interfaz."""
        # Frame principal
        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Crear panel de configuración inicial
        self._create_config_panel()
    
    def _create_config_panel(self):
        """Crea el panel de configuración inicial."""
        # Limpiar frame
        for widget in self.main_frame.winfo_children():
            widget.destroy()
        
        # Título
        title_label = ctk.CTkLabel(
            self.main_frame,
            text="🧠 Cerebro Digital",
            font=("Arial", 24, "bold")
        )
        title_label.pack(pady=(10, 20))
        
        # Sección URL
        url_label = ctk.CTkLabel(
            self.main_frame,
            text="URL de YouTube:",
            font=("Arial", 14)
        )
        url_label.pack(pady=(10, 5))
        
        self.url_entry = ctk.CTkEntry(
            self.main_frame,
            width=350,
            placeholder_text="https://www.youtube.com/watch?v=..."
        )
        self.url_entry.pack(pady=5)
        
        # Botón Nuevo Estudio
        nuevo_btn = ctk.CTkButton(
            self.main_frame,
            text="📚 Nuevo Estudio",
            command=self._on_nuevo_estudio_click,
            font=("Arial", 14, "bold"),
            height=40
        )
        nuevo_btn.pack(pady=15)
        
        # Separador
        separator = ctk.CTkFrame(self.main_frame, height=2)
        separator.pack(fill="x", pady=20)
        
        # Info adicional
        info_text = (
            "\n💡 Instrucciones:\n\n"
            "1. Ingresa la URL de un video de YouTube\n"
            "2. Haz clic en 'Nuevo Estudio' para comenzar\n"
            "3. Usa los atajos globales para tomar notas:\n"
            "   • Ctrl+Alt+N: Nota rápida (con timestamp manual)\n"
            "   • Ctrl+Alt+S: Captura de pantalla\n"
            "   • Ctrl+Alt+M: Dictado por voz\n"
            "   • Ctrl+Alt+V: Smart Paste"
        )
        info_label = ctk.CTkLabel(
            self.main_frame,
            text=info_text,
            font=("Arial", 11),
            text_color="gray"
        )
        info_label.pack(pady=20)
    
    def _create_active_study_panel(self):
        """Crea el panel de estudio activo."""
        # Limpiar frame
        for widget in self.main_frame.winfo_children():
            widget.destroy()
        
        # Título con nombre del video
        video_title = self.markdown_file.stem if self.markdown_file else "Estudio Activo"
        
        title_label = ctk.CTkLabel(
            self.main_frame,
            text=f"📚 {video_title[:30]}...",
            font=("Arial", 16, "bold"),
            wraplength=350
        )
        title_label.pack(pady=(10, 20))
        
        # Sección de atajos
        atajos_label = ctk.CTkLabel(
            self.main_frame,
            text="⌨️ Atajos Activos:",
            font=("Arial", 14, "bold")
        )
        atajos_label.pack(pady=(10, 10))
        
        # Lista de atajos
        atajos_frame = ctk.CTkFrame(self.main_frame)
        atajos_frame.pack(fill="x", padx=20, pady=10)
        
        for hotkey_name in HOTKEY_NAMES.values():
            atajo_label = ctk.CTkLabel(
                atajos_frame,
                text=f"• {hotkey_name}",
                font=("Arial", 12),
                anchor="w"
            )
            atajo_label.pack(fill="x", padx=10, pady=3)
        
        # Botones de acción
        btn_frame = ctk.CTkFrame(self.main_frame)
        btn_frame.pack(fill="x", padx=20, pady=20)
        
        abrir_btn = ctk.CTkButton(
            btn_frame,
            text="📝 Abrir Markdown",
            command=self._on_abrir_markdown_click,
            height=35
        )
        abrir_btn.pack(fill="x", pady=5)
        
        carpeta_btn = ctk.CTkButton(
            btn_frame,
            text="📁 Abrir Carpeta",
            command=self._on_abrir_carpeta_click,
            height=35
        )
        carpeta_btn.pack(fill="x", pady=5)
        
        finalizar_btn = ctk.CTkButton(
            btn_frame,
            text="🏁 Finalizar Estudio",
            command=self._on_finalizar_estudio_click,
            fg_color="red",
            hover_color="darkred",
            height=35
        )
        finalizar_btn.pack(fill="x", pady=(15, 5))
        
        # Indicador de estado
        status_label = ctk.CTkLabel(
            self.main_frame,
            text="✅ Atajos globales activos",
            font=("Arial", 11),
            text_color="green"
        )
        status_label.pack(pady=10)
    
    def _on_nuevo_estudio_click(self):
        """Maneja click en Nuevo Estudio."""
        url = self.url_entry.get().strip()
        
        if not url:
            messagebox.showwarning(
                "URL requerida",
                "Por favor ingresa una URL de YouTube"
            )
            return
        
        # Mostrar progreso
        progress_window = self._show_progress("Preparando entorno de estudio...")
        
        def process_in_thread():
            try:
                # Preparar entorno
                result = self.orchestrator.prepare_study_environment(url)
                
                # Actualizar UI en thread principal
                self.after(0, lambda: self._on_study_prepared(result, progress_window))
                
            except Exception as e:
                logger.error(f"Error preparando estudio: {e}")
                self.after(0, lambda: self._on_study_error(str(e), progress_window))
        
        # Ejecutar en thread separado
        thread = threading.Thread(target=process_in_thread, daemon=True)
        thread.start()
    
    def _on_study_prepared(self, result, progress_window):
        """Maneja resultado de preparación de estudio."""
        progress_window.destroy()
        
        if result['success']:
            self.study_folder = Path(result['study_folder'])
            self.markdown_file = Path(result['markdown_file'])
            self.is_study_active = True
            
            # Configurar screenshot manager
            self.screenshot_manager.set_study_folder(self.study_folder)
            
            # Activar atajos globales
            self._activate_hotkeys()
            
            # Cambiar a panel de estudio activo
            self._create_active_study_panel()
            
            messagebox.showinfo(
                "Estudio Preparado",
                f"Entorno creado exitosamente:\n\n"
                f"📁 {self.study_folder.name}\n"
                f"📝 {self.markdown_file.name}"
            )
        else:
            messagebox.showerror(
                "Error",
                f"No se pudo preparar el estudio:\n\n{result['error']}"
            )
    
    def _on_study_error(self, error, progress_window):
        """Maneja error en preparación de estudio."""
        progress_window.destroy()
        messagebox.showerror("Error", f"Error inesperado:\n\n{error}")
    
    def _show_progress(self, message):
        """Muestra ventana de progreso."""
        progress = ctk.CTkToplevel(self)
        progress.title("Procesando")
        progress.geometry("300x100")
        progress.attributes('-topmost', True)
        
        label = ctk.CTkLabel(progress, text=message, font=("Arial", 12))
        label.pack(pady=30)
        
        # Centrar
        progress.update_idletasks()
        x = (progress.winfo_screenwidth() // 2) - 150
        y = (progress.winfo_screenheight() // 2) - 50
        progress.geometry(f"300x100+{x}+{y}")
        
        return progress
    

    
    def _activate_hotkeys(self):
        """Activa los atajos globales."""
        # Registrar atajos
        self.hotkey_manager.register_hotkey(
            HOTKEYS['nota_rapida'],
            self._handle_nota_rapida,
            "Nota Rápida"
        )
        
        self.hotkey_manager.register_hotkey(
            HOTKEYS['captura'],
            self._handle_captura_inteligente,
            "Captura Inteligente"
        )
        
        self.hotkey_manager.register_hotkey(
            HOTKEYS['dictado'],
            self._handle_dictado_voz,
            "Dictado por Voz"
        )
        
        self.hotkey_manager.register_hotkey(
            HOTKEYS['smart_paste'],
            self._handle_smart_paste,
            "Smart Paste"
        )
        
        # Iniciar listener
        self.hotkey_manager.start()
        
        logger.info("Atajos globales activados")
    
    def _deactivate_hotkeys(self):
        """Desactiva los atajos globales."""
        self.hotkey_manager.stop()
        logger.info("Atajos globales desactivados")
    
    def _handle_nota_rapida(self):
        """Maneja atajo de nota rápida con OCR."""
        self.event_queue.put(('nota_rapida', None))
    
    def _handle_captura_inteligente(self):
        """Maneja atajo de captura inteligente."""
        self.event_queue.put(('captura', None))
    
    def _handle_dictado_voz(self):
        """Maneja atajo de dictado por voz."""
        self.event_queue.put(('dictado', None))
    
    def _handle_smart_paste(self):
        """Maneja atajo de smart paste."""
        self.event_queue.put(('smart_paste', None))
    
    def _process_queue(self):
        """Procesa eventos de la cola (thread-safe)."""
        try:
            # Procesar eventos del hotkey manager
            self.hotkey_manager.process_events()
            
            # Procesar eventos propios
            while True:
                event_type, data = self.event_queue.get_nowait()
                
                if event_type == 'nota_rapida':
                    self._execute_nota_rapida()
                elif event_type == 'captura':
                    self._execute_captura()
                elif event_type == 'dictado':
                    self._execute_dictado()
                elif event_type == 'smart_paste':
                    self._execute_smart_paste()
                    
        except queue.Empty:
            pass
        finally:
            # Reprogramar
            self.after(100, self._process_queue)
    
    def _execute_nota_rapida(self):
        """Ejecuta nota rápida con entrada manual de timestamp."""
        if not self.is_study_active:
            return
        
        try:
            # Pedir timestamp al usuario
            timestamp = self._ask_timestamp()
            
            if not timestamp:
                return  # Usuario canceló
            
            # Pedir nota al usuario
            nota_dialog = NotaDialog(self, timestamp)
            
        except Exception as e:
            logger.error(f"Error en nota rápida: {e}")
            messagebox.showerror("Error", f"Error inesperado:\n\n{e}")
    
    def _ask_timestamp(self) -> Optional[str]:
        """
        Pide timestamp al usuario mediante diálogo simple.
        
        Returns:
            Timestamp en formato MM:SS o HH:MM:SS, o None si canceló
        """
        # Obtener último timestamp usado (o 00:00 por defecto)
        initial_value = getattr(self, '_last_timestamp', "00:00")
        
        # Diálogo simple de entrada
        timestamp = simpledialog.askstring(
            "⏱️ Timestamp del Video",
            "Ingresa el timestamp actual del video:\n(Formato: MM:SS o HH:MM:SS)\n\nEjemplos: 05:30 o 1:23:45",
            initialvalue=initial_value
        )
        
        if not timestamp:
            return None
        
        # Validar formato
        if self._validate_timestamp(timestamp):
            self._last_timestamp = timestamp  # Guardar para próxima vez
            return timestamp
        else:
            messagebox.showwarning(
                "Formato Inválido",
                "El timestamp debe estar en formato MM:SS o HH:MM:SS\n\n"
                "Ejemplos válidos:\n"
                "  • 05:30\n"
                "  • 1:23:45\n"
                "  • 00:15"
            )
            # Reintentar
            return self._ask_timestamp()
    
    def _validate_timestamp(self, timestamp: str) -> bool:
        """
        Valida formato de timestamp.
        
        Args:
            timestamp: String a validar
        
        Returns:
            True si es válido, False si no
        """
        import re
        patterns = [
            r'^\d{1,2}:\d{2}$',        # MM:SS
            r'^\d{1,2}:\d{2}:\d{2}$',  # HH:MM:SS
        ]
        return any(re.match(pattern, timestamp) for pattern in patterns)
    
    def _execute_captura(self):
        """Ejecuta captura inteligente con timestamp."""
        if not self.is_study_active:
            return
        
        try:
            # Paso 1: Capturar pantalla primero
            img_path_str = self.screenshot_manager.capture_fullscreen()
            img_path_obj = Path(img_path_str)
            
            # Paso 2: Pedir timestamp al usuario
            timestamp = self._ask_timestamp()
            
            if not timestamp:
                # Usuario canceló - eliminar captura
                try:
                    full_path = self.study_folder / img_path_str
                    if full_path.exists():
                        full_path.unlink()
                        logger.info(f"Captura eliminada (usuario canceló): {img_path_obj.name}")
                except:
                    pass
                return
            
            # Paso 3: Generar referencia Markdown con timestamp
            md_ref = f"**[[{timestamp}]]** {self.screenshot_manager.get_markdown_reference(img_path_str)}"
            
            # Paso 4: Insertar en Markdown
            self._insert_to_markdown(md_ref, section="Registro Visual")
            
            # Notificación
            self._show_notification(f"📸 Captura guardada [{timestamp}]: {img_path_obj.name}")
            
        except Exception as e:
            logger.error(f"Error en captura: {e}")
            messagebox.showerror("Error", f"Error al capturar:\n\n{e}")
    
    def _execute_dictado(self):
        """Ejecuta dictado por voz con timestamp."""
        if not self.is_study_active:
            return
        
        if not self.voice_manager:
            messagebox.showerror(
                "Voz no disponible",
                "El módulo de voz no está disponible.\n"
                "Verifica que PyAudio esté instalado."
            )
            return
        
        try:
            # Paso 1: Pedir timestamp ANTES de grabar
            timestamp = self._ask_timestamp()
            
            if not timestamp:
                return  # Usuario canceló
            
            # Paso 2: Mostrar indicador de grabación
            indicator = self._show_voice_indicator()
            
            def on_transcription(text):
                # Cerrar indicador
                self.after(0, indicator.destroy)
                
                if text:
                    # Abrir diálogo para editar con timestamp
                    self.after(0, lambda: self._show_transcription_dialog(text, timestamp))
                else:
                    self.after(0, lambda: messagebox.showinfo(
                        "Sin voz",
                        "No se detectó voz o no se pudo transcribir"
                    ))
            
            # Paso 3: Iniciar escucha
            self.voice_manager.listen_once(on_transcription)
            
        except VoiceError as e:
            indicator.destroy()
            messagebox.showerror("Error de Voz", str(e))
        except Exception as e:
            indicator.destroy()
            logger.error(f"Error en dictado: {e}")
            messagebox.showerror("Error", f"Error inesperado:\n\n{e}")
    
    def _show_voice_indicator(self):
        """Muestra indicador de escucha de voz."""
        indicator = ctk.CTkToplevel(self)
        indicator.title("Escuchando")
        indicator.geometry("250x80")
        indicator.attributes('-topmost', True)
        
        label = ctk.CTkLabel(
            indicator,
            text="🎤 Escuchando...",
            font=("Arial", 16, "bold")
        )
        label.pack(pady=25)
        
        # Centrar
        indicator.update_idletasks()
        x = (indicator.winfo_screenwidth() // 2) - 125
        y = (indicator.winfo_screenheight() // 2) - 40
        indicator.geometry(f"250x80+{x}+{y}")
        
        return indicator
    
    def _show_transcription_dialog(self, text, timestamp):
        """Muestra diálogo con texto transcrito y timestamp."""
        dialog = TranscriptionDialog(self, text, timestamp)
    
    def _execute_smart_paste(self):
        """
        Ejecuta smart paste.
        
        CAMBIO CRÍTICO:
        - NO inserta en "Notas Cronológicas"
        - Inserta SIEMPRE al final del archivo Markdown
        - Bajo la sección "# 4. Síntesis Final"
        - SIN intentar ponerle timestamp
        """
        if not self.is_study_active:
            return
        
        try:
            # Leer portapapeles
            clipboard_text = pyperclip.paste()
            
            if not clipboard_text:
                messagebox.showinfo("Portapapeles vacío", "No hay texto en el portapapeles")
                return
            
            # Formatear como texto simple (sin timestamp, sin cita)
            formatted = f"{clipboard_text.strip()}\n\n"
            
            # Insertar en Markdown bajo "Síntesis Final"
            self._insert_to_markdown(formatted, section="Síntesis Final")
            
            # Notificación
            self._show_notification("📋 Texto pegado en Síntesis Final")
            
        except Exception as e:
            logger.error(f"Error en smart paste: {e}")
            messagebox.showerror("Error", f"Error al pegar:\n\n{e}")
    
    def _insert_to_markdown(self, content: str, section: str = "Notas Cronológicas"):
        """
        Inserta contenido en el archivo Markdown.
        
        Args:
            content: Contenido a insertar
            section: Sección donde insertar
        """
        if not self.markdown_file or not self.markdown_file.exists():
            logger.error("Archivo Markdown no existe")
            return
        
        try:
            # Leer archivo
            with open(self.markdown_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
            
            # Buscar sección
            section_line = -1
            for i, line in enumerate(lines):
                if section in line:
                    section_line = i
                    break
            
            if section_line == -1:
                # Si la sección no existe, agregar al final
                logger.warning(f"Sección '{section}' no encontrada, agregando al final")
                lines.append(f"\n{content}\n")
            else:
                # Insertar después del encabezado de sección
                # Buscar siguiente línea vacía o siguiente sección
                insert_line = section_line + 1
                
                # Saltar comentarios y líneas vacías
                while insert_line < len(lines) and (
                    lines[insert_line].strip().startswith('<!--') or
                    lines[insert_line].strip() == ''
                ):
                    insert_line += 1
                
                # Insertar contenido
                lines.insert(insert_line, f"{content}\n")
            
            # Guardar archivo
            with open(self.markdown_file, 'w', encoding='utf-8') as f:
                f.writelines(lines)
            
            logger.info(f"Contenido insertado en sección '{section}'")
            
        except Exception as e:
            logger.error(f"Error insertando en Markdown: {e}")
            raise
    
    def _show_notification(self, message: str):
        """Muestra notificación temporal."""
        notification = ctk.CTkToplevel(self)
        notification.title("")
        notification.geometry("300x60")
        notification.attributes('-topmost', True)
        notification.overrideredirect(True)
        
        label = ctk.CTkLabel(
            notification,
            text=message,
            font=("Arial", 12)
        )
        label.pack(pady=20)
        
        # Posicionar en esquina inferior derecha
        x = notification.winfo_screenwidth() - 320
        y = notification.winfo_screenheight() - 100
        notification.geometry(f"300x60+{x}+{y}")
        
        # Auto-cerrar después de 2 segundos
        notification.after(2000, notification.destroy)
    
    def _on_abrir_markdown_click(self):
        """Abre el archivo Markdown en el editor por defecto."""
        if self.markdown_file and self.markdown_file.exists():
            import os
            os.startfile(str(self.markdown_file))
    
    def _on_abrir_carpeta_click(self):
        """Abre la carpeta del estudio."""
        if self.study_folder and self.study_folder.exists():
            import os
            os.startfile(str(self.study_folder))
    
    def _on_finalizar_estudio_click(self):
        """Finaliza el estudio activo."""
        response = messagebox.askyesno(
            "Finalizar Estudio",
            "¿Deseas finalizar el estudio actual?\n\n"
            "Los atajos globales se desactivarán."
        )
        
        if response:
            self._deactivate_hotkeys()
            self.is_study_active = False
            self.study_folder = None
            self.markdown_file = None
            
            # Volver a panel de configuración
            self._create_config_panel()
            
            messagebox.showinfo("Estudio Finalizado", "Estudio finalizado correctamente")
    
    def _on_closing(self):
        """Maneja cierre de la aplicación."""
        if self.is_study_active:
            response = messagebox.askyesno(
                "Cerrar Aplicación",
                "Hay un estudio activo.\n\n¿Deseas cerrar la aplicación?"
            )
            
            if not response:
                return
        
        # Detener hotkeys
        self._deactivate_hotkeys()
        
        # Cerrar aplicación
        self.destroy()


class NotaDialog(ctk.CTkToplevel):
    """Diálogo para ingresar nota rápida."""
    
    def __init__(self, parent, timestamp):
        super().__init__(parent)
        
        self.parent = parent
        self.timestamp = timestamp
        
        self.title("Nota Rápida")
        self.geometry("500x300")
        self.attributes('-topmost', True)
        
        # Centrar
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - 250
        y = (self.winfo_screenheight() // 2) - 150
        self.geometry(f"500x300+{x}+{y}")
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Crea widgets del diálogo."""
        # Timestamp
        ts_label = ctk.CTkLabel(
            self,
            text=f"⏱️ Timestamp: {self.timestamp}",
            font=("Arial", 16, "bold")
        )
        ts_label.pack(pady=10)
        
        # Título
        titulo_label = ctk.CTkLabel(self, text="Título:", font=("Arial", 12))
        titulo_label.pack(pady=(10, 5))
        
        self.titulo_entry = ctk.CTkEntry(self, width=450)
        self.titulo_entry.pack(pady=5)
        self.titulo_entry.focus()
        
        # Nota
        nota_label = ctk.CTkLabel(self, text="Nota:", font=("Arial", 12))
        nota_label.pack(pady=(10, 5))
        
        self.nota_text = ctk.CTkTextbox(self, width=450, height=100)
        self.nota_text.pack(pady=5)
        
        # Botones
        btn_frame = ctk.CTkFrame(self)
        btn_frame.pack(pady=20)
        
        guardar_btn = ctk.CTkButton(
            btn_frame,
            text="💾 Guardar",
            command=self._on_guardar,
            width=120
        )
        guardar_btn.pack(side="left", padx=5)
        
        cancelar_btn = ctk.CTkButton(
            btn_frame,
            text="❌ Cancelar",
            command=self.destroy,
            width=120,
            fg_color="gray"
        )
        cancelar_btn.pack(side="left", padx=5)
        
        # Bind Enter
        self.bind('<Return>', lambda e: self._on_guardar())
    
    def _on_guardar(self):
        """Guarda la nota."""
        titulo = self.titulo_entry.get().strip()
        nota = self.nota_text.get("1.0", "end").strip()
        
        if not titulo:
            messagebox.showwarning("Título requerido", "Ingresa un título para la nota")
            return
        
        # Formatear nota
        formatted = f"- **[[{self.timestamp}]] {titulo}:** {nota}\n"
        
        # Insertar en Markdown
        try:
            self.parent._insert_to_markdown(formatted, section="Notas Cronológicas")
            self.parent._show_notification(f"✅ Nota guardada: {self.timestamp}")
            self.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Error al guardar nota:\n\n{e}")


class TranscriptionDialog(ctk.CTkToplevel):
    """Diálogo para editar texto transcrito con timestamp."""
    
    def __init__(self, parent, text, timestamp):
        super().__init__(parent)
        
        self.parent = parent
        self.text = text
        self.timestamp = timestamp
        
        self.title("Texto Transcrito")
        self.geometry("500x280")
        self.attributes('-topmost', True)
        
        # Centrar
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - 250
        y = (self.winfo_screenheight() // 2) - 140
        self.geometry(f"500x280+{x}+{y}")
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Crea widgets del diálogo."""
        # Timestamp
        ts_label = ctk.CTkLabel(
            self,
            text=f"⏱️ Timestamp: {self.timestamp}",
            font=("Arial", 14, "bold")
        )
        ts_label.pack(pady=10)
        
        # Título
        label = ctk.CTkLabel(
            self,
            text="🎤 Edita el texto transcrito:",
            font=("Arial", 12)
        )
        label.pack(pady=5)
        
        # Texto
        self.text_box = ctk.CTkTextbox(self, width=450, height=120)
        self.text_box.pack(pady=10)
        self.text_box.insert("1.0", self.text)
        self.text_box.focus()
        
        # Botones
        btn_frame = ctk.CTkFrame(self)
        btn_frame.pack(pady=15)
        
        insertar_btn = ctk.CTkButton(
            btn_frame,
            text="💾 Insertar",
            command=self._on_insertar,
            width=120
        )
        insertar_btn.pack(side="left", padx=5)
        
        cancelar_btn = ctk.CTkButton(
            btn_frame,
            text="❌ Cancelar",
            command=self.destroy,
            width=120,
            fg_color="gray"
        )
        cancelar_btn.pack(side="left", padx=5)
    
    def _on_insertar(self):
        """Inserta el texto en el Markdown con timestamp."""
        text = self.text_box.get("1.0", "end").strip()
        
        if text:
            # Insertar en Markdown con timestamp
            formatted = f"**[[{self.timestamp}]]** {text}\n\n"
            
            try:
                self.parent._insert_to_markdown(formatted, section="Notas Cronológicas")
                self.parent._show_notification(f"✅ Texto insertado [{self.timestamp}]")
                self.destroy()
            except Exception as e:
                messagebox.showerror("Error", f"Error al insertar:\n\n{e}")
        else:
            self.destroy()
