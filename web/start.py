#!/usr/bin/env python3
"""
Script de inicio rápido para la aplicación web
Ejecuta el backend Flask e intenta abrir el navegador automáticamente
"""

import os
import sys
import subprocess
import webbrowser
import time
from pathlib import Path

def main():
    print("\n" + "="*70)
    print("  🚀 DETECTOR DE PERSONAS - INICIAR APLICACIÓN WEB")
    print("="*70)
    
    # Detectar sistema operativo
    sistema = sys.platform
    print(f"✓ Sistema: {sistema}")
    
    # Obtener ruta del proyecto
    script_dir = Path(__file__).parent
    web_dir = script_dir
    
    print(f"✓ Carpeta web: {web_dir}")
    
    # Verificar archivos necesarios
    print("\n📋 Verificando archivos necesarios...")
    
    archivos_necesarios = [
        'app_backend.py',
        'index.html',
        'app.js',
        'style.css'
    ]
    
    for archivo in archivos_necesarios:
        path = web_dir / archivo
        if path.exists():
            print(f"  ✓ {archivo}")
        else:
            print(f"  ✗ {archivo} - FALTA")
            return False
    
    # Verificar modelo YOLO
    model_path = script_dir.parent / "yolov8n.pt"
    if model_path.exists():
        print(f"  ✓ yolov8n.pt")
    else:
        print(f"  ✗ yolov8n.pt - FALTA (La descargaremos en tiempo de ejecución)")
    
    # Verificar python/person_detector.py
    person_detector_path = script_dir.parent / "python" / "person_detector.py"
    if person_detector_path.exists():
        print(f"  ✓ person_detector.py")
    else:
        print(f"  ✗ person_detector.py - FALTA")
        return False
    
    # Instalar requisitos si es necesario
    print("\n📦 Verificando dependencias...")
    try:
        import flask
        import flask_cors
        print("  ✓ Flask y CORS instalados")
    except ImportError:
        print("  ⚠ Instalando dependencias...")
        subprocess.run(
            [sys.executable, '-m', 'pip', 'install', '-q', '-r', 'requirements.txt'],
            cwd=web_dir
        )
        print("  ✓ Dependencias instaladas")
    
    # Iniciar backend
    print("\n🔥 Iniciando backend Flask...")
    print("  URL: http://localhost:5000")
    print("  Web: http://localhost:5000/web/index.html")
    print("  Presiona Ctrl+C para detener\n")
    
    try:
        # Cambiar a directorio web
        os.chdir(web_dir)
        
        # Ejecutar backend
        subprocess.Popen([sys.executable, 'app_backend.py'])
        
        # Esperar a que inicie el servidor
        time.sleep(3)
        
        # Intentar abrir navegador
        print("📱 Abriendo navegador...")
        try:
            webbrowser.open('http://localhost:5000/web/index.html')
            print("✓ Navegador abierto\n")
        except Exception as e:
            print(f"⚠ No se pudo abrir navegador automáticamente: {e}")
            print("  Abre manualmente: http://localhost:5000/web/index.html\n")
        
        # Mantener proceso activo
        while True:
            time.sleep(1)
    
    except KeyboardInterrupt:
        print("\n\n👋 Aplicación detenida. ¡Hasta luego!")
        return True
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
