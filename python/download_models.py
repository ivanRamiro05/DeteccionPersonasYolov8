"""
Script para descargar los modelos de YOLO preentrenados
Versión simplificada para Windows
"""

import os
import sys
from pathlib import Path

def install_ultralytics():
    """Instalar ultralytics si no está disponible"""
    try:
        from ultralytics import YOLO
        print("✓ Ultralytics importado correctamente")
        return True
    except ImportError:
        print("Installing ultralytics (this may take a few minutes)...")
        result = os.system("py -m pip install ultralytics")
        if result == 0:
            print("✓ Ultralytics instalado correctamente")
            return True
        else:
            print("✗ Error instalando ultralytics")
            return False

def download_models():
    """Descargar modelos de YOLO"""
    try:
        from ultralytics import YOLO
    except ImportError:
        print("✗ Ultralytics no disponible")
        return False

    print("\n" + "="*70)
    print("DESCARGANDO MODELOS DE YOLO")
    print("="*70 + "\n")

    modelos = [
        ("yolov8n.pt", "Nano (6.3 MB) - ⚡ MÁS RÁPIDO - Recomendado para MÓVIL"),
        ("yolov8s.pt", "Small (22 MB) - ⚡⚡ Balance"),
        ("yolov8m.pt", "Medium (49 MB) - ⚡ Más precisión"),
    ]

    successful = 0
    failed = 0

    for modelo, descripcion in modelos:
        try:
            print(f"📥 Descargando {modelo}...")
            print(f"   {descripcion}")
            yolo = YOLO(modelo)
            print(f"   ✓ {modelo} descargado exitosamente\n")
            successful += 1
        except Exception as e:
            print(f"   ✗ Error: {str(e)[:100]}\n")
            failed += 1

    print("="*70)
    print(f"DESCARGA COMPLETADA: {successful} éxito, {failed} fallido")
    print("="*70 + "\n")

    # Verificar archivos en ~/.ultralytics/weights/
    weights_dir = Path.home() / ".ultralytics" / "weights"
    if weights_dir.exists():
        print(f"✓ Modelos disponibles en: {weights_dir}\n")
        for f in weights_dir.glob("yolov8*.pt"):
            size_mb = f.stat().st_size / (1024*1024)
            print(f"   • {f.name} ({size_mb:.1f} MB)")
    
    print("\n✓ Los modelos están listos para usar en person_detector.py")
    return successful > 0

if __name__ == "__main__":
    print("="*70)
    print("UTILIDAD DE DESCARGA DE MODELOS YOLOV8")
    print("="*70 + "\n")
    
    if install_ultralytics():
        download_models()
    else:
        print("✗ No se pudo instalar ultralytics")
        sys.exit(1)
