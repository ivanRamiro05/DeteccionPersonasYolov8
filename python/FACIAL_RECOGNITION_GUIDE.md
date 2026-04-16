# Guía: Contador de Personas con Identificación Facial

## ¿Qué cambió?

El sistema ahora **identifica personas por su rostro** para evitar contarlas múltiples veces. Cada persona se cuenta **UNA SOLA VEZ**, incluso si pasa por la zona varias veces.

### Antes (Sin Facial):
- ❌ Si una persona pasa por la zona 3 veces = cuenta 3
- ❌ Usa solo tracking por movimiento

### Ahora (Con Facial + Tracking):
- ✅ Si una persona pasa 3 veces = cuenta 1
- ✅ Identifica por rostro + tracking para máxima precisión

---

## Características Principales

### 1. **Detección de Rostros**
- Extrae características del rostro usando **face_recognition** (si está instalado)
- Respaldo a OpenCV cascade classifiers

### 2. **Base de Datos de Rostros**
- Almacena embeddings de rostros identificados
- Compara nuevas detecciones contra la BD

### 3. **Contador Único**
- Cada persona recibe un ID único: `face_X`
- Se registra en `counted_persons` cuando entra por primera vez
- No se repite el conteo aunque vuelva a entrar

### 4. **Visualización Mejorada**
```
VERDE     = Rostro detectado e identificado
AMARILLO  = Persona detectada pero sin rostro visible
ROJO      = Fuera de la zona
```

---

## Instalación

### 1. Instalar dependencias (RECOMENDADO):
```bash
cd python/
pip install -r requirements.txt
```

### 2. Sin face_recognition (alternativa):
El sistema funcionará con OpenCV cascade classifiers (menos preciso pero más rápido).

---

## Uso

### Opción 1: Webcam Interactiva (RECOMENDADO)
```bash
python example_usage.py
```
1. Selecciona opción `1`
2. Define la zona de conteo (mínimo 3 puntos = clic izquierdo)
3. Presiona ENTER para confirmar
4. Sistema inicia y cuenta automáticamente

### Opción 2: Procesar Video
```bash
python example_usage.py
```
1. Selecciona opción `2`
2. Ingresa ruta del video
3. Define zona de conteo
4. El video se procesa y guarda con "\_detected.mp4"

---

## Ejemplo de Código Manual

```python
from person_detector import PersonCounterROI

# Crear detector CON identificación facial
detector = PersonCounterROI(
    model_path="yolov8n.pt",
    confidence_threshold=0.45,
    use_face_recognition=True  # ← IMPORTANTE
)

# Definir zona de conteo
roi_points = [(100, 100), (300, 100), (350, 400), (50, 400)]
detector.set_roi_zone(roi_points)

# Procesar video
detector.process_video(
    "video.mp4",
    output_path="video_output.mp4",
    roi_points=roi_points,
    display=True
)

# Ver resultados
print(f"Total personas contadas: {detector.person_count_total}")
print(f"Rostros identificados: {len(detector.face_encodings_db)}")
```

---

## Parámetros Clave

### PersonCounterROI

| Parámetro | Tipo | Default | Descripción |
|----------|------|---------|------------|
| `model_path` | str | "yolov8n.pt" | Modelo YOLO a usar |
| `confidence_threshold` | float | 0.5 | Confianza mínima (0-1) |
| `use_face_recognition` | bool | True | Activar reconocimiento facial |

### Métodos Importantes

```python
# Detectar y contar
results = detector.detect_and_count(frame)
# Retorna: dict con 'detections', 'count_in_roi', 'total_counted'

# Establecer zona de conteo
detector.set_roi_zone([(x1,y1), (x2,y2), (x3,y3), ...])

# Obtener estadísticas
print(detector.person_count_total)           # Total contado
print(len(detector.face_encodings_db))       # Rostros en BD
print(detector.counted_persons)              # Set de IDs contados
```

---

## Información de Salida

En la consola verás:
```
✓ Nueva persona contada: face_0 (Total: 1)
✓ Nueva persona contada: face_1 (Total: 2)
```

En pantalla (panel superior):
- **En zona**: Personas dentro de ROI en el frame actual
- **TOTAL CONTADAS**: Personas únicas que han pasado
- **Rostros identificados**: Cantidad en base de datos

---

## Solución de Problemas

### 1. "face_recognition no instalado"
```bash
# Instalar manualmente (Windows puede necesitar compilación)
pip install face-recognition
```
El sistema fallará a modo OpenCV. Ver pasos de compilación en:
https://github.com/ageitgey/face_recognition

### 2. Rendimiento lento
- Usa modelo `yolov8n.pt` (más ligero)
- Reduce `confidence_threshold` a 0.35
- Disminuye resolución de video

### 3. Muchas detecciones falsas
- Aumenta `confidence_threshold` a 0.6-0.7
- Verifica iluminación de la zona

### 4. No detecta rostros
- Asegúrate de tener `use_face_recognition=True`
- Aproxima rostros a la cámara
- Mejor iluminación frontal

---

## Diferencia: Con vs Sin Facial

### Script SIN reconocimiento:
```python
detector = PersonCounterROI(use_face_recognition=False)
# Usa solo tracking por ID de YOLO
```

### Script CON reconocimiento (RECOMENDADO):
```python
detector = PersonCounterROI(use_face_recognition=True)
# Combina YOLO tracking + embeddings de rostro
```

---

## Métricas

El sistema reporta en tiempo real:
- **FPS**: Frames por segundo
- **Frames**: Total procesados
- **Total contadas**: Personas únicas
- **Rostros en BD**: Cantidad identificados

Ejemplo:
```
📊 Frames: 300 | FPS: 28.5 | Total contadas: 5 | Rostros BD: 5
```

---

## Notas Técnicas

1. **Face Recognition vs OpenCV**:
   - **face_recognition**: Red neuronal (dlib), más preciso
   - **OpenCV**: Cascade classifier, más rápido

2. **Embeddings**:
   - Vector de 128 dimensiones (face_recognition)
   - Distancia < 0.4 = misma persona

3. **Tracking**:
   - YOLO BoTSORT para continuidad
   - IDs faciales como backupvalidación

4. **Performance**:
   - CPU: ~10-15 FPS con face_recognition
   - GPU: ~30 FPS con face_recognition
   - CPU: ~25-30 FPS con OpenCV solo

---

## Próximos Pasos

- [ ] Guardar rostros identificados a archivo
- [ ] Agregar re-identificación persistente entre sesiones
- [ ] Dashboard con historial de personas
- [ ] Exportar estadísticas a CSV

---

¡Listo! El sistema ahora identifica personas y las cuenta solo una vez.
