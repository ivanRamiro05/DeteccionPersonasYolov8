"""
GUÍA RÁPIDA - EJECUTAR EL DETECTOR DE PERSONAS

Este script muestra cómo usar el detector de forma más simple.
"""

# ============================================================================
# 1. INSTALACIÓN RÁPIDA
# ============================================================================
# Abrir terminal en la carpeta del proyecto y ejecutar:
#
# cd python
# pip install -r requirements.txt
#
# ============================================================================

# ============================================================================
# 2. OPCIÓN 1: USAR WEBCAM (MÁS SIMPLE)
# ============================================================================

from person_detector import PersonCounterROI

# Crear detector
detector = PersonCounterROI(
    model_path="yolov8n.pt",  # Nano = rápido, pequeño
    confidence_threshold=0.5
)

# Definir zona de interés (ROI) - rectángulo
# Formato: (x1, y1), (x2, y1), (x2, y2), (x1, y2)
roi_points = [
    (100, 100),    # Arriba izquierda
    (900, 100),    # Arriba derecha
    (900, 700),    # Abajo derecha
    (100, 700)     # Abajo izquierda
]

print("=== DETECTOR DE PERSONAS ===")
print("Presiona 'q' para salir")
print(f"ROI establecida: {roi_points}")

# Ejecutar detección
detector.process_video(
    0,                          # 0 = webcam
    roi_points=roi_points,
    display=True
)

print(f"Total contado: {detector.person_count_total}")

# ============================================================================
# 3. OPCIÓN 2: PROCESAR ARCHIVO DE VIDEO
# ============================================================================

# from person_detector import PersonCounterROI
#
# detector = PersonCounterROI("yolov8n.pt")
#
# roi_points = [(100, 100), (900, 100), (900, 700), (100, 700)]
#
# detector.process_video(
#     "video_entrada.mp4",
#     output_path="video_salida.mp4",
#     roi_points=roi_points,
#     display=True
# )

# ============================================================================
# 4. OPCIÓN 3: PROCESAMIENTO MANUAL FRAME A FRAME
# ============================================================================

# import cv2
# from person_detector import PersonCounterROI
#
# detector = PersonCounterROI("yolov8n.pt")
# roi_points = [(100, 100), (900, 100), (900, 700), (100, 700)]
# detector.set_roi_zone(roi_points)
#
# cap = cv2.VideoCapture(0)
#
# while True:
#     ret, frame = cap.read()
#     if not ret:
#         break
#
#     # Procesar frame
#     results = detector.detect_and_count(frame)
#
#     # Dibujar resultados
#     annotated = detector.draw_detections(frame, results)
#
#     # Mostrar
#     cv2.imshow('Detection', annotated)
#
#     if cv2.waitKey(1) & 0xFF == ord('q'):
#         break
#
# cap.release()
# cv2.destroyAllWindows()
# print(f"Total detectado: {detector.person_count_total}")

# ============================================================================
# 5. OPCIÓN 4: USAR EJEMPLO INTERACTIVO
# ============================================================================

# Ejecutar el script interactivo:
# python example_usage.py
#
# Selecciona:
# 1. Demo con webcam (requiere seleccionar ROI)
# 2. Procesar video
# 3. Demo batch processing

# ============================================================================
# 6. CONVERTIR MODELO A TENSORFLOW LITE
# ============================================================================

# Ejecutar en terminal:
# python model_converter.py
#
# Genera:
# - yolov8n.tflite (para Android)
# - yolov8n.onnx (formato alternativo)
# - yolov8n_int8.tflite (modelo cuantizado, más pequeño)

# ============================================================================
# 7. CONFIGURACIÓN DE PARÁMETROS
# ============================================================================

# Confianza (0-1): Qué tan seguro debe estar antes de detectar
#   0.3 = Más detecciones pero falsos positivos
#   0.5 = Balance (recomendado)
#   0.7 = Solo detecciones seguras

# Modelos disponibles:
#   yolov8n.pt = Nano (más rápido, menos preciso)
#   yolov8s.pt = Small
#   yolov8m.pt = Medium
#   yolov8l.pt = Large (más preciso, más lento)

# ============================================================================
# 8. SOLUCIÓN DE PROBLEMAS
# ============================================================================

# "ModuleNotFoundError: No module named 'ultralytics'"
#   → Ejecutar: pip install ultralytics
#
# "Model not found, downloading..."
#   → Esperar a que descargue el modelo (~40 MB)
#
# FPS bajo
#   → Usar modelo más pequeño (nano)
#   → Aumentar threshold de confianza
#   → Usar GPU: CUDA instalado
#
# Error al cargar cámara
#   → Verificar permisos
#   → Probar con archivo de video en lugar de webcam

# ============================================================================
# 9. MODELOS COMPARACIÓN
# ============================================================================

# ┌─────────┬──────────┬──────────┬────────────┐
# │ Modelo  │ Tamaño   │ FPS (GPU)│ Precisión  │
# ├─────────┼──────────┼──────────┼────────────┤
# │ nano    │ 6.3 MB   │ 250+     │ 80% ⭐⭐   │ ← MÓVIL
# │ small   │ 22 MB    │ 165+     │ 87% ⭐⭐⭐   │
# │ medium  │ 49 MB    │ 123+     │ 90% ⭐⭐⭐⭐ │
# │ large   │ 83 MB    │ 87+      │ 93% ⭐⭐⭐⭐⭐│
# └─────────┴──────────┴──────────┴────────────┘

# ============================================================================
# 10. ROI (REGIÓN DE INTERÉS) - EJEMPLOS
# ============================================================================

# Rectángulo simple
roi_rect = [(100, 100), (900, 100), (900, 700), (100, 700)]

# Triángulo
roi_triangle = [(500, 100), (900, 700), (100, 700)]

# Polígono irregular
roi_polygon = [
    (200, 150),
    (600, 100),
    (800, 300),
    (700, 500),
    (300, 600),
    (100, 400)
]

# Pantalla completa
roi_full = [(0, 0), (1280, 0), (1280, 720), (0, 720)]

print("ROI examples:")
print(f"  Rectángulo: {roi_rect}")
print(f"  Triángulo: {roi_triangle}")
print(f"  Polígono: {roi_polygon}")

# ============================================================================
# NOTAS IMPORTANTES
# ============================================================================

# 1. El modelo se descarga automáticamente (primera ejecución)
# 2. Requiere GPU o CPU potente para tiempo real
# 3. La aplicación Android requiere Android Studio para compilar
# 4. El model TFLite es mucho más pequeño que el original (~6MB)
# 5. Para móvil, siempre usar modelo "nano" para mejor rendimiento

# ============================================================================
