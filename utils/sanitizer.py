"""
Utilidades para sanitización de nombres de archivo.
Asegura compatibilidad con el sistema de archivos de Windows.
"""

import re
from typing import Optional


def sanitize_filename(name: str, max_length: int = 200, replacement: str = "_") -> str:
    """
    Sanitiza un nombre de archivo para que sea compatible con Windows.
    
    Elimina o reemplaza caracteres prohibidos en Windows: < > : " / \\ | ? *
    También maneja espacios múltiples y limita la longitud del nombre.
    
    Args:
        name: Nombre original del archivo
        max_length: Longitud máxima permitida (default: 200)
        replacement: Carácter para reemplazar los prohibidos (default: "_")
    
    Returns:
        Nombre sanitizado y seguro para usar como nombre de archivo
    
    Examples:
        >>> sanitize_filename("Mi Video: Parte 1/2")
        'Mi Video_ Parte 1_2'
        >>> sanitize_filename("¿Cómo funciona? | Tutorial")
        '¿Cómo funciona_ _ Tutorial'
    """
    if not name:
        return "untitled"
    
    # Caracteres prohibidos en Windows
    forbidden_chars = r'[<>:"/\\|?*]'
    
    # Reemplazar caracteres prohibidos
    sanitized = re.sub(forbidden_chars, replacement, name)
    
    # Reemplazar múltiples espacios o guiones bajos consecutivos con uno solo
    sanitized = re.sub(r'[\s_]+', ' ', sanitized)
    
    # Eliminar espacios al inicio y final
    sanitized = sanitized.strip()
    
    # Eliminar puntos al final (Windows no permite nombres que terminen en punto)
    sanitized = sanitized.rstrip('.')
    
    # Limitar longitud
    if len(sanitized) > max_length:
        sanitized = sanitized[:max_length].strip()
    
    # Si después de sanitizar queda vacío, usar nombre por defecto
    if not sanitized:
        return "untitled"
    
    return sanitized


def sanitize_path_component(component: str, max_length: int = 200) -> str:
    """
    Sanitiza un componente de ruta (nombre de carpeta o archivo).
    Alias de sanitize_filename para mayor claridad semántica.
    
    Args:
        component: Componente de ruta a sanitizar
        max_length: Longitud máxima permitida
    
    Returns:
        Componente sanitizado
    """
    return sanitize_filename(component, max_length)
