"""
Generador de Reporte de Cambios
Muestra un resumen visual de los archivos modificados/creados
"""

from pathlib import Path
from datetime import datetime

def generate_report():
    """Genera reporte visual de cambios."""
    
    print("=" * 80)
    print("REPORTE DE CAMBIOS - CORRECCIONES CRÍTICAS")
    print("=" * 80)
    print(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Versión: 2.1")
    print("=" * 80)
    print()
    
    # Archivos modificados
    modified_files = [
        {
            'path': 'core/youtube_extractor.py',
            'status': '🔧 REESCRITO',
            'lines': 220,
            'description': 'Configuración explícita para subtítulos automáticos'
        },
        {
            'path': 'utils/hotkey_manager.py',
            'status': '🔧 REESCRITO',
            'lines': 280,
            'description': 'Migrado de pynput a keyboard para atajos globales'
        }
    ]
    
    # Archivos nuevos
    new_files = [
        {
            'path': 'run_admin.bat',
            'status': '✨ NUEVO',
            'lines': 60,
            'description': 'Script de auto-elevación con permisos de administrador'
        },
        {
            'path': 'CORRECCIONES_CRITICAS.md',
            'status': '✨ NUEVO',
            'lines': 250,
            'description': 'Documentación completa de correcciones'
        },
        {
            'path': 'test_correcciones.py',
            'status': '✨ NUEVO',
            'lines': 200,
            'description': 'Script de pruebas automatizadas'
        },
        {
            'path': 'ENTREGA_FINAL.md',
            'status': '✨ NUEVO',
            'lines': 180,
            'description': 'Resumen ejecutivo de entrega'
        }
    ]
    
    # Mostrar archivos modificados
    print("📝 ARCHIVOS MODIFICADOS:")
    print("-" * 80)
    for file in modified_files:
        print(f"{file['status']:12} {file['path']:40} ({file['lines']:3} líneas)")
        print(f"             → {file['description']}")
        print()
    
    # Mostrar archivos nuevos
    print("📦 ARCHIVOS NUEVOS:")
    print("-" * 80)
    for file in new_files:
        print(f"{file['status']:12} {file['path']:40} ({file['lines']:3} líneas)")
        print(f"             → {file['description']}")
        print()
    
    # Estadísticas
    total_modified = len(modified_files)
    total_new = len(new_files)
    total_lines_modified = sum(f['lines'] for f in modified_files)
    total_lines_new = sum(f['lines'] for f in new_files)
    total_lines = total_lines_modified + total_lines_new
    
    print("=" * 80)
    print("📊 ESTADÍSTICAS:")
    print("-" * 80)
    print(f"Archivos modificados:     {total_modified}")
    print(f"Archivos nuevos:          {total_new}")
    print(f"Total archivos afectados: {total_modified + total_new}")
    print()
    print(f"Líneas modificadas:       {total_lines_modified:,}")
    print(f"Líneas nuevas:            {total_lines_new:,}")
    print(f"Total líneas:             {total_lines:,}")
    print("=" * 80)
    print()
    
    # Estructura del proyecto
    print("📁 ESTRUCTURA DEL PROYECTO:")
    print("-" * 80)
    print("""
Resumen-de-videos-U2/
│
├── core/
│   ├── __init__.py
│   ├── youtube_extractor.py        🔧 REESCRITO
│   ├── markdown_generator.py
│   ├── directory_manager.py
│   └── study_session.py
│
├── utils/
│   ├── __init__.py
│   ├── hotkey_manager.py           🔧 REESCRITO
│   ├── sanitizer.py
│   ├── ocr_manager.py
│   ├── voice_manager.py
│   └── screenshot_manager.py
│
├── gui/
│   ├── __init__.py
│   └── cerebro_digital.py
│
├── config/
│   ├── __init__.py
│   ├── settings.py
│   └── ocr_region.json
│
├── main.py
├── main_gui.py
├── requirements.txt
│
├── run_admin.bat                   ✨ NUEVO
├── test_correcciones.py            ✨ NUEVO
├── CORRECCIONES_CRITICAS.md        ✨ NUEVO
├── ENTREGA_FINAL.md                ✨ NUEVO
│
├── README.md
├── INICIO_RAPIDO.md
├── DOCUMENTACION_TECNICA.md
└── cerebro_digital.log
    """)
    
    print("=" * 80)
    print("✅ VERIFICACIÓN DE ARCHIVOS:")
    print("-" * 80)
    
    # Verificar que los archivos existen
    base_path = Path(".")
    
    all_files = modified_files + new_files
    for file in all_files:
        file_path = base_path / file['path']
        if file_path.exists():
            size = file_path.stat().st_size
            print(f"✓ {file['path']:50} ({size:,} bytes)")
        else:
            print(f"✗ {file['path']:50} (NO ENCONTRADO)")
    
    print("=" * 80)
    print()
    
    # Próximos pasos
    print("🚀 PRÓXIMOS PASOS:")
    print("-" * 80)
    print("1. Ejecutar: pip install -r requirements.txt")
    print("2. Ejecutar: run_admin.bat")
    print("3. Probar atajos globales (Ctrl+Alt+N, S, M, V)")
    print("4. Probar descarga de subtítulos automáticos")
    print("5. Verificar logs en cerebro_digital.log")
    print("=" * 80)
    print()
    
    print("✅ REPORTE GENERADO EXITOSAMENTE")
    print()


if __name__ == "__main__":
    generate_report()
