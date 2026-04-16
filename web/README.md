# 🎯 Detector de Personas - Aplicación Web

Interfaz web moderna para detección de personas con YOLO y reconocimiento facial. Replicas todas las funcionalidades de `example_usage.py` pero en una aplicación web interactiva.

## 🚀 Características

✅ **3 Modos de Operación:**
- 📷 Webcam en tiempo real con identificación facial
- 🎬 Procesamiento de videos guardados con ROI interactiva
- ⚙️ Procesamiento por lotes (batch) de 300 frames

✅ **Identificación Facial Avanzada:**
- Cada persona se cuenta una sola vez
- Base de datos de rostros en memoria
- Evita contar múltiples veces a la misma persona

✅ **Interfaz Intuitiva:**
- Selector de modo visual
- Panel de controles responsive
- Estadísticas en tiempo real
- Registro de actividad
- Descarga de datos en CSV

✅ **Configuración Flexible:**
- Control de confianza (confidence score)
- Activar/desactivar identificación facial
- Selección de zona de conteo (ROI)
- Nombre personalizado para archivos CSV

## 📋 Requisitos

```
Python 3.8+
CUDA 11.8+ (recomendado para GPU)
Navegador moderno (Chrome, Firefox, Edge)
Cámara web conectada (para modo webcam)
```

## 🔧 Instalación

### 1. Instalar dependencias del backend

```bash
cd web
pip install -r requirements.txt
```

### 2. Verificar estructura de archivos

Asegúrate de que tienes:
- `web/app_backend.py` - Backend Flask
- `web/index.html` - Frontend
- `web/style.css` - Estilos
- `web/app.js` - Lógica JavaScript
- `../yolov8n.pt` - Modelo YOLO entrenado
- `../python/person_detector.py` - Detector principal

Estructura esperada:
```
Deteccion de personas/
├── web/
│   ├── app_backend.py
│   ├── index.html
│   ├── style.css
│   ├── app.js
│   └── requirements.txt
├── python/
│   ├── person_detector.py
│   └── requirements.txt
├── yolov8n.pt
└── ...
```

## ▶️ Cómo Ejecutar

### Terminal 1: Backend Flask

```bash
cd Deteccion\ de\ personas/web
python app_backend.py
```

Verás:
```
  BACKEND - DETECTOR DE PERSONAS CON YOLO
============================================================
✓ API disponible en: http://localhost:5000
✓ Frontend abre en: http://localhost:5000/web/index.html
✓ Presiona Ctrl+C para salir
============================================================
```

### Terminal 2: Abrir en navegador

```bash
http://localhost:5000/web/index.html
```

O abre manualmente en tu navegador favorito la URL anterior.

## 📖 Guía de Uso

### Modo 1: Webcam (Recomendado)

1. Haz clic en **📷 Webcam**
2. Ajusta la **Confianza** si es necesario (45% por defecto)
3. Asegúrate de que **Identificación Facial** esté activada ✓
4. Haz clic en **▶️ Iniciar**
5. Permite acceso a la cámara web
6. El sistema mostrará:
   - Bounding boxes verdes = Rostro detectado
   - Bounding boxes amarillos = Sin rostro
   - Panel con estadísticas en tiempo real
7. Presiona **⏹️ Detener** para finalizar
8. Haz clic en **💾 Descargar CSV** para exportar datos

### Modo 2: Video Guardado

1. Haz clic en **🎬 Video Guardado**
2. Haz clic en **🎯 Cargar Video** para seleccionar un archivo `.mp4`
3. Se mostrará el primer frame del video
4. **Define la Zona de Conteo (ROI):**
   - Haz clic izquierdo para agregar puntos
   - Haz clic derecho para eliminar puntos
   - Se necesitan mínimo 3 puntos
   - Se dibujará un polígono verde
5. Haz clic en **✓ Confirmar ROI**
6. Ajusta confianza e identificación facial
7. Haz clic en **▶️ Iniciar**
8. El video se procesará con los parámetros configurados
9. Descarga CSV al finalizar

### Modo 3: Procesamiento por Lotes

1. Haz clic en **⚙️ Procesamiento por Lotes**
2. Configura parámetros (confianza, identificación facial)
3. Haz clic en **▶️ Iniciar**
4. Permite acceso a cámara
5. Capturará 300 frames automáticamente
6. Se mostrarán estadísticas cada 30 frames
7. Al finalizar, descarga CSV

## 🎚️ Controles

| Control | Descripción |
|---------|------------|
| **Confianza** | Umbral mínimo de detección (0.3-0.95) |
| **Identificación Facial** | Activar/desactivar reconocimiento facial |
| **Nombre CSV** | Nombre personalizado para descarga |
| **▶️ Iniciar** | Comienza captura/procesamiento |
| **⏹️ Detener** | Detiene la captura actual |
| **💾 Descargar CSV** | Exporta datos en formato CSV |

## 📊 Estadísticas en Tiempo Real

- **En zona actualmente**: Personas detectadas en ROI en el frame actual
- **Total contadas (únicas)**: Personas diferentes detectadas durante toda la sesión
- **Rostros identificados**: Rostros únicos en la base de datos
- **FPS**: Frames por segundo procesados
- **Tiempo transcurrido**: Duración de la sesión

## 📁 Archivos Generados

Los archivos CSV se descargan automáticamente en tu carpeta `Descargas`. Formato:

```csv
frame,total_counted,count_in_roi,face_count,fps
0,0,0,0,30.5
1,1,0,0,31.2
2,1,1,1,31.0
...
```

## 🔧 Solución de Problemas

### "Backend no disponible"
- Asegúrate de ejecutar `python app_backend.py` antes
- Verifica que el puerto 5000 no esté en uso
- Intenta: `lsof -i :5000` (Mac/Linux) o `netstat -ano | findstr 5000` (Windows)

### "Modelo no encontrado"
- Verifica que `yolov8n.pt` esté en la carpeta raíz del proyecto
- Si no lo tienes, descárgalo:
  ```bash
  cd ../python
  python download_models.py
  ```

### Cámara no funciona
- Verifica permisos de acceso a cámara
- Intenta en otro navegador
- Reinicia el navegador

### Lentitud / FPS bajo
- Reduce la resolución de entrada
- Aumenta el threshold de confianza
- Desactiva identificación facial si no la necesitas
- Usa GPU si disponible

### Error "Use Face Recognition"
- Asegúrate de que `face_recognition` está instalado
- En `python/`:
  ```bash
  pip install face-recognition face-recognition-models
  ```

## 📈 Optimización

### Para mejor rendimiento:
1. **GPU**: Instala CUDA y torch con soporte GPU
2. **Modelo más ligero**: Usa `yolov8n.pt` (nano) en lugar de otros
3. **Resolución**: Webcam automáticamente optimiza (1280x720)
4. **Confianza**: Aumenta threshold para menos detecciones falsas

### Para mejor precisión:
1. **Iluminación**: Asegura buena iluminación
2. **Confianza baja**: 0.4-0.45 para más detecciones
3. **Identificación facial**: Mantén activada para precisión

## 🛠️ Personalización

### Cambiar puerto del backend

Edita `app_backend.py`:
```python
app.run(
    host='0.0.0.0',
    port=5000,  # <- Cambiar aquí
    ...
)
```

Y actualiza en `app.js`:
```javascript
const API_BASE = 'http://localhost:5000/api';  // <- Cambiar puerto
```

### Modificar interfaz

Todos los estilos están en `style.css`. Ejemplos:
- Colores en `:root { --primary: #2563eb; ... }`
- Logos en HTML (`📷`, `🎬`, etc.) - cambiar emoji
- Fuentes en `body { font-family: ... }`

## 📝 API Backend

### POST `/api/detect`
Detectar personas en imagen

```json
{
    "image": "data:image/jpeg;base64,...",
    "confidence": 0.45,
    "use_face_recognition": true,
    "mode": "webcam|batch|video"
}
```

Respuesta:
```json
{
    "count_in_roi": 2,
    "total_counted": 5,
    "face_count": 3,
    "fps": 30.5,
    "detections": [...],
    "roi_points": [[x1,y1], [x2,y2], ...]
}
```

### POST `/api/upload-video`
Subir video para procesamiento

### POST `/api/process-video`
Procesar video completo

### GET `/api/health`
Verificar estado del backend

## 📄 Licencia

Proyecto de Inteligencia Artificial II - Octavo Semestre

## 👨‍💻 Estructura del Código

```
app.js
├── Configuración inicial
├── Funciones de logging
├── Manejo de modos
├── ROI Selector (clase)
├── Webcam (captura en tiempo real)
├── Video Processing
├── Batch Processing
├── Dibujo de detecciones
├── Exportar CSV
└── Event Listeners

app_backend.py
├── Inicialización Flask
├── /api/health - Health check
├── /api/detect - Detección individual
├── /api/upload-video - Subida de videos
├── /api/get-frame - Obtener frame
├── /api/process-video - Procesar video
├── /api/export-csv - Exportar datos
├── /api/stats - Estadísticas
└── /api/reset - Reiniciar sistema
```

## 💡 Tips

1. Para máximo rendimiento, usa **GPU**
2. Abre **DevTools** (F12) para ver logs de JavaScript
3. Verifica la terminal del backend para logs de Python
4. El registro de actividad es scrolleable hacia arriba
5. Puedes **pausar/reanudar** con ⏹️ y ▶️

## 🎓 Ejemplo Completo

1. Ejecuta backend: `python web/app_backend.py`
2. Abre: `http://localhost:5000/web/index.html`
3. Selecciona **Webcam**
4. Presiona **Iniciar**
5. Espera unos segundos a que reconozca rostros
6. Verás en el panel:
   - ✓ Personas en zona
   - ✓ Total únicas
   - ✓ Rostros identificados
7. Presiona **Detener**
8. Descarga CSV con datos

¡Listo! 🎉

---

**Documentación técnica**: Ver `person_detector.py` para detalles de detección
**Tutorial YOLO**: Ver `FACIAL_RECOGNITION_GUIDE.md`
**Configuración**: Ver `config.json`
