"""
Gestor de atajos globales de teclado.
VERSIÓN CORREGIDA: Usa librería 'keyboard' para mejor compatibilidad con Windows.
La librería 'keyboard' funciona a nivel de hooks de Windows y no requiere foco de ventana.
"""

import logging
import threading
import queue
from typing import Callable, Dict, Set

try:
    import keyboard
except ImportError:
    raise ImportError("keyboard no instalado. Ejecuta: pip install keyboard")


logger = logging.getLogger(__name__)


class HotkeyManager:
    """
    Gestiona atajos globales de teclado usando la librería 'keyboard'.
    
    VENTAJAS DE 'keyboard' sobre 'pynput':
    - Funciona a nivel de hooks de Windows (más bajo nivel)
    - No requiere foco de ventana
    - Mejor compatibilidad con aplicaciones en segundo plano
    - Requiere permisos de administrador en Windows
    """
    
    def __init__(self):
        """Inicializa el gestor de atajos."""
        self.hotkeys = {}  # {hotkey_string: {'callback': func, 'name': str}}
        self.registered_hooks = []  # Lista de hooks registrados
        self.is_running = False
        self.event_queue = queue.Queue()
        
        logger.info("HotkeyManager inicializado (usando librería 'keyboard')")
        logger.warning("IMPORTANTE: Esta aplicación requiere permisos de administrador para atajos globales")
    
    def register_hotkey(self, keys: Set[str], callback: Callable, name: str = ""):
        """
        Registra un atajo de teclado global.
        
        Args:
            keys: Set de teclas (ej: {'ctrl', 'alt', 'n'})
            callback: Función a llamar cuando se presione el atajo
            name: Nombre descriptivo del atajo
        
        Ejemplo:
            register_hotkey({'ctrl', 'alt', 'n'}, mi_funcion, "Nota Rápida")
        """
        # Convertir set a string compatible con 'keyboard'
        # Formato: 'ctrl+alt+n'
        hotkey_string = self._normalize_hotkey(keys)
        
        self.hotkeys[hotkey_string] = {
            'callback': callback,
            'name': name or hotkey_string,
            'keys': keys
        }
        
        logger.info(f"Atajo registrado: {name or hotkey_string} -> {hotkey_string}")
    
    def unregister_hotkey(self, keys: Set[str]):
        """
        Desregistra un atajo.
        
        Args:
            keys: Set de teclas del atajo
        """
        hotkey_string = self._normalize_hotkey(keys)
        
        if hotkey_string in self.hotkeys:
            # Desregistrar del sistema
            try:
                keyboard.remove_hotkey(hotkey_string)
            except Exception as e:
                logger.warning(f"Error al desregistrar atajo del sistema: {e}")
            
            del self.hotkeys[hotkey_string]
            logger.info(f"Atajo desregistrado: {hotkey_string}")
    
    def start(self):
        """
        Inicia el listener de atajos globales.
        
        IMPORTANTE: Requiere permisos de administrador en Windows.
        """
        if self.is_running:
            logger.warning("HotkeyManager ya está corriendo")
            return
        
        try:
            # Registrar todos los atajos en el sistema
            for hotkey_string, info in self.hotkeys.items():
                try:
                    # Crear wrapper thread-safe para el callback
                    def make_callback(callback_func, hotkey_name):
                        def wrapper():
                            # Poner evento en queue para procesamiento thread-safe
                            self.event_queue.put({
                                'type': 'hotkey',
                                'name': hotkey_name,
                                'callback': callback_func
                            })
                            logger.info(f"Atajo detectado: {hotkey_name}")
                        return wrapper
                    
                    # Registrar hotkey con keyboard
                    keyboard.add_hotkey(
                        hotkey_string,
                        make_callback(info['callback'], info['name']),
                        suppress=False  # No suprimir el atajo (permitir que otras apps lo reciban)
                    )
                    
                    self.registered_hooks.append(hotkey_string)
                    logger.info(f"✓ Atajo activado: {info['name']} ({hotkey_string})")
                    
                except Exception as e:
                    logger.error(f"Error al registrar atajo {hotkey_string}: {e}")
            
            self.is_running = True
            logger.info("Listener de atajos iniciado correctamente")
            logger.info(f"Total de atajos activos: {len(self.registered_hooks)}")
            
        except Exception as e:
            logger.error(f"Error crítico al iniciar HotkeyManager: {e}")
            logger.error("¿La aplicación se está ejecutando con permisos de administrador?")
            raise
    
    def stop(self):
        """Detiene el listener de atajos globales."""
        if not self.is_running:
            return
        
        try:
            # Desregistrar todos los atajos
            for hotkey_string in self.registered_hooks:
                try:
                    keyboard.remove_hotkey(hotkey_string)
                except Exception as e:
                    logger.warning(f"Error al desregistrar {hotkey_string}: {e}")
            
            self.registered_hooks.clear()
            self.is_running = False
            
            logger.info("Listener de atajos detenido")
            
        except Exception as e:
            logger.error(f"Error al detener HotkeyManager: {e}")
    
    def _normalize_hotkey(self, keys: Set[str]) -> str:
        """
        Normaliza un set de teclas al formato de 'keyboard'.
        
        Args:
            keys: Set de teclas (ej: {'ctrl_l', 'alt_l', 'n'})
        
        Returns:
            String en formato 'keyboard' (ej: 'ctrl+alt+n')
        
        Conversiones:
            - 'ctrl_l' o 'ctrl' -> 'ctrl'
            - 'alt_l' o 'alt' -> 'alt'
            - 'shift_l' o 'shift' -> 'shift'
            - 'win' o 'cmd' -> 'windows'
        """
        normalized = []
        
        for key in keys:
            key_lower = key.lower()
            
            # Normalizar teclas modificadoras
            if 'ctrl' in key_lower:
                normalized.append('ctrl')
            elif 'alt' in key_lower:
                normalized.append('alt')
            elif 'shift' in key_lower:
                normalized.append('shift')
            elif key_lower in ('win', 'cmd', 'windows'):
                normalized.append('windows')
            else:
                # Tecla normal (letra, número, etc.)
                normalized.append(key_lower)
        
        # Ordenar para consistencia (modificadores primero)
        modifier_order = {'ctrl': 0, 'alt': 1, 'shift': 2, 'windows': 3}
        
        def sort_key(k):
            return (modifier_order.get(k, 99), k)
        
        normalized.sort(key=sort_key)
        
        # Unir con '+'
        return '+'.join(normalized)
    
    def get_event_queue(self) -> queue.Queue:
        """
        Retorna la cola de eventos para procesamiento thread-safe.
        
        Returns:
            Queue con eventos de atajos
        """
        return self.event_queue
    
    def process_events(self):
        """
        Procesa eventos pendientes en la cola.
        Debe llamarse desde el thread principal (GUI).
        
        Ejemplo de uso en GUI:
            def update_gui(self):
                self.hotkey_manager.process_events()
                self.after(100, self.update_gui)  # Llamar cada 100ms
        """
        try:
            while True:
                event = self.event_queue.get_nowait()
                
                if event['type'] == 'hotkey':
                    # Ejecutar callback en el thread principal
                    try:
                        event['callback']()
                    except Exception as e:
                        logger.error(f"Error ejecutando callback de atajo: {e}")
                        
        except queue.Empty:
            pass
    
    def get_registered_hotkeys(self) -> Dict:
        """
        Retorna diccionario de atajos registrados.
        
        Returns:
            Dict con información de atajos {hotkey_string: name}
        """
        return {
            hotkey_string: info['name']
            for hotkey_string, info in self.hotkeys.items()
        }
    
    def clear_all(self):
        """Limpia todos los atajos registrados."""
        # Detener primero si está corriendo
        if self.is_running:
            self.stop()
        
        self.hotkeys.clear()
        logger.info("Todos los atajos limpiados")
    
    def is_admin(self) -> bool:
        """
        Verifica si la aplicación tiene permisos de administrador.
        
        Returns:
            bool: True si tiene permisos de administrador
        """
        try:
            import ctypes
            return ctypes.windll.shell32.IsUserAnAdmin() != 0
        except Exception:
            return False


# Atajos predefinidos para la aplicación
DEFAULT_HOTKEYS = {
    'nota_rapida': {'ctrl', 'alt', 'n'},
    'captura': {'ctrl', 'alt', 's'},
    'dictado': {'ctrl', 'alt', 'm'},
    'smart_paste': {'ctrl', 'alt', 'v'}
}
