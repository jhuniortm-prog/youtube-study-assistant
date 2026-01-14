"""
Gestor de reconocimiento de voz para dictado.
Maneja grabación y transcripción con SpeechRecognition.
"""

from typing import Tuple, Optional
import logging
import threading
from typing import Optional, Callable

try:
    import speech_recognition as sr
except ImportError:
    raise ImportError("SpeechRecognition no instalado. Ejecuta: pip install SpeechRecognition")


logger = logging.getLogger(__name__)


class VoiceError(Exception):
    """Excepción base para errores de voz."""
    pass


class MicrophoneNotFoundError(VoiceError):
    """No se encontró micrófono."""
    pass


class TranscriptionError(VoiceError):
    """Error en transcripción de voz."""
    pass


class AudioError(VoiceError):
    """Error en captura de audio."""
    pass


class VoiceManager:
    """Gestiona grabación y transcripción de voz."""
    
    def __init__(self, language: str = 'es-ES'):
        """
        Inicializa el gestor de voz.
        
        Args:
            language: Código de idioma para reconocimiento (default: español)
        """
        self.language = language
        self.recognizer = sr.Recognizer()
        self.is_listening = False
        self.listen_thread = None
        
        # Configurar reconocedor
        self.recognizer.energy_threshold = 300
        self.recognizer.dynamic_energy_threshold = True
        self.recognizer.pause_threshold = 0.8
        
        # Verificar micrófono
        if not self._check_microphone():
            raise MicrophoneNotFoundError(
                "No se detectó micrófono. "
                "Verifica que esté conectado y configurado correctamente."
            )
        
        logger.info(f"VoiceManager inicializado (idioma: {language})")
    
    def _check_microphone(self) -> bool:
        """Verifica que haya micrófono disponible."""
        try:
            mic_list = sr.Microphone.list_microphone_names()
            return len(mic_list) > 0
        except Exception as e:
            logger.error(f"Error al verificar micrófono: {e}")
            return False
    
    def test_microphone(self) -> Tuple[bool, str]:
        """
        Prueba el micrófono.
        
        Returns:
            (success, message): Tupla con resultado y mensaje
        """
        try:
            with sr.Microphone() as source:
                logger.info("Ajustando ruido ambiente...")
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                logger.info("Micrófono funcionando correctamente")
                return True, "Micrófono OK"
        except Exception as e:
            error_msg = f"Error en micrófono: {e}"
            logger.error(error_msg)
            return False, error_msg
    
    def start_listening(self, callback: Callable[[str], None], toggle_mode: bool = True):
        """
        Inicia escucha de voz.
        
        Args:
            callback: Función a llamar con texto transcrito
            toggle_mode: Si True, toggle on/off; si False, mantener presionado
        """
        if self.is_listening:
            logger.info("Ya está escuchando, deteniendo...")
            self.stop_listening()
            return
        
        self.is_listening = True
        
        # Ejecutar en hilo separado
        self.listen_thread = threading.Thread(
            target=self._listen_worker,
            args=(callback,),
            daemon=True
        )
        self.listen_thread.start()
        
        logger.info("Escucha de voz iniciada")
    
    def _listen_worker(self, callback: Callable[[str], None]):
        """Worker thread para escuchar voz."""
        try:
            with sr.Microphone() as source:
                logger.info("Ajustando ruido ambiente...")
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                
                logger.info("Escuchando...")
                
                # Escuchar con timeout
                audio = self.recognizer.listen(
                    source,
                    timeout=5,
                    phrase_time_limit=15
                )
                
                if not self.is_listening:
                    # Cancelado
                    return
                
                logger.info("Procesando audio...")
                
                # Transcribir
                try:
                    text = self.recognizer.recognize_google(
                        audio,
                        language=self.language
                    )
                    
                    logger.info(f"Texto transcrito: '{text}'")
                    callback(text)
                    
                except sr.UnknownValueError:
                    logger.warning("No se pudo entender el audio")
                    callback("")
                    
                except sr.RequestError as e:
                    error_msg = f"Error en servicio de reconocimiento: {e}"
                    logger.error(error_msg)
                    raise TranscriptionError(error_msg)
                    
        except sr.WaitTimeoutError:
            logger.warning("Timeout esperando voz")
            callback("")
            
        except Exception as e:
            logger.error(f"Error en escucha: {e}")
            raise AudioError(f"Error al capturar audio: {e}")
            
        finally:
            self.is_listening = False
    
    def stop_listening(self):
        """Detiene la escucha activa."""
        if self.is_listening:
            self.is_listening = False
            logger.info("Escucha de voz detenida")
    
    def listen_once(self, callback: Callable[[str], None], timeout: int = 5, phrase_limit: int = 15):
        """
        Escucha una vez y transcribe.
        
        Args:
            callback: Función a llamar con texto transcrito
            timeout: Segundos máximos esperando inicio de voz
            phrase_limit: Segundos máximos de frase
        """
        def worker():
            try:
                with sr.Microphone() as source:
                    self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                    
                    logger.info("Escuchando (una vez)...")
                    audio = self.recognizer.listen(
                        source,
                        timeout=timeout,
                        phrase_time_limit=phrase_limit
                    )
                    
                    logger.info("Transcribiendo...")
                    text = self.recognizer.recognize_google(audio, language=self.language)
                    
                    logger.info(f"Transcrito: '{text}'")
                    callback(text)
                    
            except sr.UnknownValueError:
                logger.warning("No se entendió el audio")
                callback("")
            except sr.WaitTimeoutError:
                logger.warning("Timeout esperando voz")
                callback("")
            except Exception as e:
                logger.error(f"Error: {e}")
                callback("")
        
        thread = threading.Thread(target=worker, daemon=True)
        thread.start()
    
    def get_microphone_list(self) -> list:
        """
        Obtiene lista de micrófonos disponibles.
        
        Returns:
            Lista de nombres de micrófonos
        """
        try:
            return sr.Microphone.list_microphone_names()
        except Exception as e:
            logger.error(f"Error al listar micrófonos: {e}")
            return []
