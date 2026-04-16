# Sistema de Detección y Conteo de Personas con YOLOv8

## Descripción

Aplicación completa de detección y conteo de personas en tiempo real usando YOLOv8 (nano, small, medium, large). Incluye:

- **Detección de personas** en tiempo real usando YOLOv8
- **Conteo automático** de personas en una zona de interés (ROI)
- **Conversión a TensorFlow Lite** para dispositivos móviles
- **Aplicación Android** lista para compilar a APK

## Estructura del Proyecto

```
Deteccion de personas/
├── python/
│   ├── requirements.txt           # Dependencias Python
│   ├── person_detector.py         # Clase principal de detección
│   ├── model_converter.py         # Conversión de modelos a TFLite
│   └── example_usage.py           # Ejemplos de uso
├── android_app/
│   ├── AndroidManifest.xml        # Configuración de la app
│   ├── build.gradle               # Dependencias de Android
│   ├── PersonDetector.java        # Detector para Android
│   ├── MainActivity.java           # Actividad principal
│   ├── CameraActivity.java        # Captura de cámara
│   ├── StatsActivity.java         # Estadísticas
│   ├── activity_main.xml          # Layout principal
│   ├── activity_camera.xml        # Layout de cámara
│   └── activity_stats.xml         # Layout de estadísticas
├── models/                         # Modelos preentrenados
└── review_y_calidad_codigo.md     # Guía de código

```

## Parte 1: Detección de Personas con Python

### Requisitos
- Python 3.8+
- CUDA (opcional, para GPU)
- Cámara web o archivo de video

### Instalación

```bash
cd python
pip install -r requirements.txt
```

### Modelos Disponibles

| Modelo | Tamaño | Velocidad | Precisión | USO |
|--------|--------|-----------|-----------|-----|
| YOLOv8n (nano) | 6.3 MB | ⚡⚡⚡ | ⭐⭐ | **Móvil** |
| YOLOv8s (small) | 22 MB | ⚡⚡ | ⭐⭐⭐ | Tablets |
| YOLOv8m (medium) | 49 MB | ⚡ | ⭐⭐⭐⭐ | Desktop |
| YOLOv8l (large) | 83 MB | - | ⭐⭐⭐⭐⭐ | Server |
| YOLOv8x (xlarge) | 135 MB | - | ⭐⭐⭐⭐⭐⭐ | Server |

### Uso

#### 1. Demo Interactivo con Webcam
```python
python example_usage.py
# Selecciona opción 1
# Haz clic para definir puntos de la ROI
# Presiona ESPACIO para comenzar
```

#### 2. Usar Clase Directamente

```python
from person_detector import PersonCounterROI

# Crear detector
detector = PersonCounterROI(model_path="yolov8n.pt", confidence_threshold=0.5)

# Definir ROI (zona de interés - polígono)
roi_points = [
    (200, 150),  # Punto superior izquierdo
    (600, 150),  # Punto superior derecho
    (700, 400),  # Punto inferior derecho
    (100, 400)   # Punto inferior izquierdo
]

# Procesar video desde webcam
detector.process_video(0, roi_points=roi_points, display=True)

# O procesar archivo de video
detector.process_video("video.mp4", 
                      output_path="output_detected.mp4",
                      roi_points=roi_points)
```

#### 3. Procesamiento Frame a Frame

```python
from person_detector import PersonCounterROI
import cv2

detector = PersonCounterROI(model_path="yolov8n.pt")
detector.set_roi_zone([(200, 150), (600, 150), (700, 400), (100, 400)])

cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        break
    
    # Detectar personas
    results = detector.detect_and_count(frame)
    
    # Dibujar detecciones
    annotated = detector.draw_detections(frame, results)
    
    cv2.imshow('Detection', annotated)
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
print(f"Total detectado: {detector.person_count_total}")
```

## Parte 2: Conversión a TensorFlow Lite

### Paso 1: Convertir Modelo

```bash
cd python
python model_converter.py
```

Esto genera:
- `yolov8n.tflite` - Modelo TensorFlow Lite
- `yolov8n.onnx` - Modelo ONNX (compatible con múltiples plataformas)
- `yolov8n_int8.tflite` - Modelo cuantizado (más pequeño, más rápido)

### Script Personalizado

```python
from model_converter import YOLOConverter

converter = YOLOConverter()

# Convertir a TFLite
tflite_path = converter.convert_to_tflite(
    model_path="yolov8n.pt",
    output_dir="../models"
)

# Convertir a ONNX
onnx_path = converter.convert_onnx(
    model_path="yolov8n.pt",
    output_dir="../models"
)

# Cuantizar (reduce tamaño 4x, aumenta velocidad 2x)
quantized_path = converter.quantize_model(
    model_path="yolov8n.pt",
    output_dir="../models",
    quantization_type="int8"
)
```

## Parte 3: Aplicación Android

### Requisitos
- Android Studio 4.2+
- JDK 11+
- API Level 24+ (Android 7.0)

### Preparación

1. **Copiar Modelo**
   - Copiar `yolov8n.tflite` a `android_app/app/src/main/assets/`

2. **Estructura de Carpetas**
   ```
   android_app/
   ├── app/src/main/
   │   ├── assets/
   │   │   └── yolov8n.tflite          # ← Copiar aquí
   │   ├── java/com/deteccion/personas/
   │   │   ├── PersonDetector.java
   │   │   ├── MainActivity.java
   │   │   ├── CameraActivity.java
   │   │   └── StatsActivity.java
   │   └── res/
   │       ├── layout/
   │       │   ├── activity_main.xml
   │       │   ├── activity_camera.xml
   │       │   └── activity_stats.xml
   │       ├── values/
   │       │   ├── colors.xml
   │       │   ├── dimens.xml
   │       │   └── strings.xml
   │       └── drawable/
   └── build.gradle
   ```

3. **Crear Archivos de Recursos**

   **res/values/colors.xml**
   ```xml
   <?xml version="1.0" encoding="utf-8"?>
   <resources>
       <color name="primary">#2196F3</color>
       <color name="accent">#FF9800</color>
       <color name="background">#121212</color>
       <color name="overlay_dark">#99000000</color>
       <color name="text_primary">#FFFFFF</color>
       <color name="text_secondary">#BDBDBD</color>
       <color name="white">#FFFFFF</color>
       <color name="black">#000000</color>
   </resources>
   ```

   **res/values/strings.xml**
   ```xml
   <?xml version="1.0" encoding="utf-8"?>
   <resources>
       <string name="app_name">Person Counter</string>
       <string name="start_camera">Iniciar Cámara</string>
       <string name="stats">Estadísticas</string>
       <string name="about">Acerca de</string>
   </resources>
   ```

### Compilación

1. Abrir en Android Studio
2. `Build` → `Build Bundle(s) / APK(s)` → `Build APKs(s)`
3. Esperar a que compile (10-15 minutos)
4. APK generado en `android_app/app/build/outputs/apk/debug/`

### Instalación en Dispositivo

```bash
# Conectar dispositivo (debe tener USB debugging habilitado)
adb install android_app/app/build/outputs/apk/debug/app-debug.apk
```

### Funcionalidades de la App

1. **Pantalla Principal**
   - Botón "Iniciar Cámara" - Abre captura en tiempo real
   - Botón "Estadísticas" - Muestra métricas
   - Botón "Acerca de" - Información de la app

2. **Cámara**
   - Captura en tiempo real
   - Dibuja bounding boxes alrededor de personas
   - Muestra ROI (zona amarilla)
   - Contador de personas en ROI
   - FPS y frames procesados
   - Permite editar ROI manualmente

3. **Estadísticas**
   - Personas detectadas hoy
   - Información de sesión actual
   - Especificaciones del modelo
   - Rendimiento del sistema

### Ajuste de ROI en Dispositivo

```
ROI Format: x1,x2,y1,y2

Ejemplo para pantalla 1080x1920:
200,1000,400,1700

Esto crea un rectángulo:
- Izquierda: 200px
- Derecha: 1000px
- Arriba: 400px
- Abajo: 1700px
```

## Optimizaciones de Rendimiento

### Python
```python
# Usar GPU (si está disponible)
import torch
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# Reducir resolución de entrada
detector = PersonCounterROI(
    model_path="yolov8n.pt",
    confidence_threshold=0.6  # Aumentar para menos detecciones falsas
)

# Aumentar batch size
results = detector.model(frames, batch=32)
```

### Android
- Usar GPU Delegate (automático si disponible)
- NNAPI Delegate como fallback
- Modelo cuantizado (int8) en lugar de float32
- Reducir resolución de entrada (320x320)

## Troubleshooting

### Python

**Error: "yolov8n.pt not found"**
```bash
# El modelo se descarga automáticamente
# Si falla, descargar manualmente:
python -c "from ultralytics import YOLO; YOLO('yolov8n.pt')"
```

**GPU no detectada**
```bash
# Verificar CUDA
python -c "import torch; print(torch.cuda.is_available())"

# Instalar CUDA (si es necesario)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
```

### Android

**Error: "Could not load model"**
- Verificar que `yolov8n.tflite` está en `assets/`
- Verificar permisos en `AndroidManifest.xml`

**Uso alto de memoria**
- Usar modelo más pequeño (nano en lugar de small)
- Reducir `BATCH_SIZE` en `PersonDetector.java`
- Habilitar cuantización int8

**Baja tasa de FPS**
- Usar GPU Delegate
- Reducir confianza threshold
- Aumentar tamaño de entrada

## Métricas Esperadas

### Rendimiento del Modelo (YOLOv8n)

| Plataforma | Resolución | FPS | Precisión | Tamaño |
|-----------|-----------|-----|-----------|---------|
| CPU (i7) | 640x640 | 45 | 80.3% | 6.3 MB |
| GPU (RTX 3080) | 640x640 | 200+ | 80.3% | 6.3 MB |
| Móvil (SD 888) | 320x320 | 35-40 | ~75% | 6.3 MB |
| Móvil (SD 625) | 320x320 | 15-20 | ~75% | 6.3 MB |

### Consumo de Recursos (Android)

- **Memoria RAM**: 150-250 MB
- **CPU**: 40-60% (un núcleo)
- **GPU**: Usa si está disponible
- **Batería**: ~2-3 horas de uso continuo

## Referencias

- [YOLOv8 Documentación](https://docs.ultralytics.com/)
- [TensorFlow Lite](https://www.tensorflow.org/lite)
- [Android CameraX](https://developer.android.com/training/camerax)
- [MediaPipe](https://mediapipe.dev/)

## Licencia

Este proyecto utiliza:
- YOLOv8: AGPL-3.0
- TensorFlow Lite: Apache 2.0
- Android: Open Source

## Autor

Desarrollado para el curso de Inteligencia Artificial II - Octavo Semestre

---

**Última actualización**: 2024
