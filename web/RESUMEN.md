# 📦 RESUMEN DE LA APLICACIÓN WEB CREADA

## ✅ Qué Se Ha Creado

Se ha desarrollado una **aplicación web completa** para detección de personas con YOLO y reconocimiento facial, con las mismas funcionalidades de `example_usage.py` pero en una interfaz moderna e intuitiva.

### 📁 Archivos Creados en `/web/`

```
web/
├── index.html ..................... Frontend HTML (interfaz)
├── style.css ...................... Estilos CSS (responsive)
├── app.js ......................... Lógica JavaScript (frontend)
├── app_backend.py ................. Backend Flask (Python)
├── requirements.txt ............... Dependencias Python
├── config.json .................... Configuración de la app
├── start.bat ...................... Script inicio (Windows)
├── start.sh ....................... Script inicio (Linux/Mac)
├── start.py ....................... Script inicio (Python)
├── README.md ...................... Documentación completa
├── INICIO_RAPIDO.md ............... Guía Windows
└── uploads/ ....................... Carpeta para videos subidos
```

---

## 🎯 Características Principales

### 1️⃣ Tres Modos de Operación

```javascript
📷 WEBCAM (Tiempo Real)
   └─ Captura en vivo con identificación facial
   └─ Cada persona se cuenta UNA sola vez
   └─ Estadísticas en tiempo real
   └─ Descargar CSV al finalizar

🎬 VIDEO GUARDADO
   └─ Procesar archivos .mp4
   └─ Selector ROI interactivo (dibujar zona)
   └─ Identificación facial avanzada
   └─ Exportar datos procesados

⚙️ BATCH PROCESSING
   └─ Capturar 300 frames automáticamente
   └─ Análisis detallado por lotes
   └─ Resultados consolidados
```

### 2️⃣ Interfaz Intuitiva

```html
📊 Panel de Estadísticas en Tiempo Real
   • En zona actualmente
   • Total contadas (únicas)
   • Rostros identificados
   • FPS (rendimiento)
   • Tiempo transcurrido

🎚️ Controles Interactivos
   • Selector de modo (3 botones)
   • Controles play/stop
   • Barra de confianza (30-95%)
   • Toggle de identificación facial
   • Carga de archivos

📋 Panel de Registro
   • Logs en tiempo real
   • Historial de actividades
   • Scrolleable
```

### 3️⃣ Detector Avanzado

```python
✓ Detector: YOLOv8 Nano
✓ Identificación: Face Recognition
✓ ROI: Selección interactiva de posiciones
✓ Base de datos: Rostros en memoria
✓ Evita duplicados: Cada persona UNA sola vez
```

---

## 🚀 Cómo Ejecutar (Windows)

### Opción 1: Script automático (MÁS FÁCIL)

```powershell
cd "Deteccion de personas\web"
.\start.bat
```

Se abrirá automáticamente. ¡Listo!

### Opción 2: Manual

```powershell
cd "Deteccion de personas\web"
pip install -r requirements.txt
python app_backend.py
```

Luego abrir navegador: `http://localhost:5000/web/index.html`

### Opción 3: Script Python

```powershell
cd "Deteccion de personas\web"
python start.py
```

---

## 📖 Guía de Uso

### Modo 1: WEBCAM (Recomendado)

```
1. Haz clic en: 📷 WEBCAM
2. (Opcional) Ajusta confianza (defecto 45%)
3. Asegúrate: ☑ Identificación Facial
4. Presiona: ▶️ INICIAR
5. Permite acceso a cámara
6. Mira estadísticas en tiempo real:
   - VERDE: Persona con rostro detectado
   - AMARILLO: Persona sin rostro
   - Cada persona se cuenta UNA sola vez
7. Presiona: ⏹️ DETENER
8. Presiona: 💾 DESCARGAR CSV
```

### Modo 2: VIDEO GUARDADO

```
1. Haz clic en: 🎬 VIDEO GUARDADO
2. Clic en: 🎯 CARGAR VIDEO → Selecciona .mp4
3. Verás primer frame del video
4. DEFINE ROI (Zona de Conteo):
   • Clic izquierdo = Agregar punto
   • Clic derecho = Eliminar punto
   • Mínimo 3 puntos → Polígono verde
5. Presiona: ✓ CONFIRMAR ROI
6. Configura parámetros
7. Presiona: ▶️ INICIAR
8. Espera a que procese
9. Descarga CSV
```

### Modo 3: BATCH (Lotes)

```
1. Haz clic en: ⚙️ PROCESAMIENTO LOTES
2. Ajusta parámetros
3. Presiona: ▶️ INICIAR
4. Permite cámara
5. Capturará 300 frames automáticamente
6. Ver progreso en log
7. Descarga CSV al finalizar
```

---

## 🎚️ Controles Disponibles

| Control | Función |
|---------|---------|
| **Confianza** | Umbral de detección (0.3-0.95) |
| **Identificación Facial** | Activar/desactivar reconocimiento |
| **Nombre CSV** | Personalizar nombre de descarga |
| **▶️ Iniciar** | Comenzar detección |
| **⏹️ Detener** | Pausar captura |
| **💾 Descargar** | Exportar datos a CSV |
| **🎯 Cargar Video** | Subir archivo .mp4 |

---

## 📊 Estadísticas en Tiempo Real

```
EN ZONA ACTUALMENTE: 2
└─ Personas detectadas en ROI en el frame actual

TOTAL CONTADAS (ÚNICAS): 5
└─ Personas diferentes detectadas en la sesión
└─ CADA PERSONA SE CUENTA UNA SOLA VEZ

ROSTROS IDENTIFICADOS: 3
└─ Rostros en base de datos

FPS: 30.5
└─ Frames por segundo procesados

TIEMPO TRANSCURRIDO: 2:45
└─ Duración total de la sesión
```

---

## 📁 Archivos Descargados

Los CSV descargados tienen formato:

```csv
frame,total_counted,count_in_roi,face_count,fps
0,0,0,0,30.5
1,1,0,0,31.2
2,1,1,1,31.0
...
```

---

## 🏗️ Arquitectura Técnica

```
┌─────────────────────────────────────────────┐
│   NAVEGADOR WEB (Frontend)                  │
│  ┌───────────────────────────────────────┐  │
│  │  HTML (index.html)                    │  │
│  │  ├─ Selector de modo                  │  │
│  │  ├─ Panel de video                    │  │
│  │  ├─ Estadísticas                      │  │
│  │  ├─ ROI Selector                      │  │
│  │  └─ Logging panel                     │  │
│  │                                       │  │
│  │  CSS (style.css)                      │  │
│  │  └─ Diseño responsive                 │  │
│  │                                       │  │
│  │  JavaScript (app.js)                  │  │
│  │  ├─ Captura webcam                    │  │
│  │  ├─ Comunicación API                  │  │
│  │  ├─ ROI selector interactivo          │  │
│  │  ├─ Estadísticas en tiempo real       │  │
│  │  └─ Exportar CSV                      │  │
│  └───────────────────────────────────────┘  │
│           ↕ fetch() HTTP JSON               │
├─────────────────────────────────────────────┤
│   SERVIDOR BACKEND (Python Flask)           │
│  ┌───────────────────────────────────────┐  │
│  │  app_backend.py                       │  │
│  │  ├─ /api/health ...................... │  │
│  │  ├─ /api/detect (IImage → JSON)  .... │  │
│  │  ├─ /api/upload-video ............... │  │
│  │  ├─ /api/get-frame ................. │  │
│  │  ├─ /api/process-video ............. │  │
│  │  ├─ /api/export-csv ................ │  │
│  │  ├─ /api/stats ..................... │  │
│  │  └─ /api/reset ..................... │  │
│  │                                       │  │
│  │  PersonCounterROI (python/)          │  │
│  │  ├─ YOLO Detection                   │  │
│  │  ├─ Face Recognition                 │  │
│  │  ├─ ROI Management                   │  │
│  │  └─ Data Tracking                    │  │
│  └───────────────────────────────────────┘  │
│           ↕ Modelos YOLO                    │
├─────────────────────────────────────────────┤
│   MODELOS (../python/)                      │
│  ├─ yolov8n.pt (Detección)                 │
│  └─ Face Recognition (Identificación)      │
└─────────────────────────────────────────────┘
```

---

## 💻 Stack Tecnológico

### Frontend
- **HTML5**: Estructura semántica
- **CSS3**: Diseño responsive con variables
- **JavaScript Vanilla**: Sin dependencias externas
- **Face-api.js**: Detección facial en navegador (opcional)

### Backend
- **Python 3.8+**: Lenguaje principal
- **Flask**: Framework web ligero
- **Flask-CORS**: Permitir peticiones cross-origin
- **OpenCV**: Procesamiento de video
- **YOLO**: Detección de objetos
- **face_recognition**: Identificación facial

### Modelos
- **YOLOv8n**: Detector de personas (nano - ligero)
- **Face Recognition**: Identificación de rostros

---

## 📝 API REST Endpoints

### POST /api/detect
```json
REQUEST {
  "image": "base64_image",
  "confidence": 0.45,
  "use_face_recognition": true,
  "mode": "webcam|batch|video"
}

RESPONSE {
  "count_in_roi": 2,
  "total_counted": 5,
  "face_count": 3,
  "fps": 30.5,
  "detections": [...],
  "roi_points": [[x,y], ...]
}
```

### GET /api/health
```json
RESPONSE {
  "status": "ok",
  "message": "Backend activo"
}
```

### POST /api/upload-video
```
Subir archivo video
multipart/form-data con "file"

RESPONSE {
  "filepath": "/path/to/video.mp4",
  "filename": "video_20240416_120000.mp4"
}
```

### Y más...

---

## 🔧 Configuración

Archivo: `web/config.json`
- Puerto backend: 5000
- API Base: http://localhost:5000/api
- Modelo: yolov8n.pt
- Confianza: 0.45 (45%)
- Batch frames: 300

---

## ⚙️ Optimizaciones Implementadas

✅ **Performance**
- Redimensionamiento automático de video
- Compresión JPEG para transferencia
- Caché de modelos
- FPS adaptativo

✅ **UX**
- Interfaz intuitiva con emojis
- Logs en tiempo real
- Estadísticas actualizadas
- Validación de entrada

✅ **Seguridad**
- CORS configurado
- Max upload: 500MB
- Validación de archivos
- Límite de procesamiento

---

## 🆘 Solución de Problemas

### Backend no inicia
```
Error: Port 5000 already in use

Solución:
netstat -ano | findstr :5000
taskkill /PID <PID> /F
```

### Conexión fallida
```
Error: Backend no disponible

Solución:
- Verifica que app_backend.py esté en /web/
- Ejecuta: python app_backend.py
- Espera "Running on http://0.0.0.0:5000"
```

### Modelo no encontrado
```
Error: yolov8n.pt no existe

Solución:
cd python/
python download_models.py
```

### Cámara no funciona
- Verifica permisos de Windows
- Intenta otro navegador
- Reinicia navegador

---

## 🎓 Usando la Aplicación

### Primer uso

```
1. Ejecuta: python app_backend.py (o start.bat)
2. Abre: http://localhost:5000/web/index.html
3. Verifica log: "Conexión al backend establecida"
4. Selecciona modo: 📷 Webcam
5. Presiona: ▶️ Iniciar
6. ¡Comienza a detectar!
```

### Para videos

```
1. Selecciona: 🎬 Video
2. Carga archivo .mp4
3. Define ROI (mínimo 3 puntos)
4. Confirma ROI
5. Procesará automáticamente
6. Verás estadísticas
7. Descarga CSV
```

---

## 📚 Documentación Completa

- **README.md**: Documentación técnica completa
- **INICIO_RAPIDO.md**: Guía de inicio para Windows
- **config.json**: Configuración personalizable

---

## 🎯 Comparación: `example_usage.py` vs Aplicación Web

| Característica | example_usage.py | Web App |
|---|---|---|
| **Interfaz** | CLI Terminal | GUI Web moderna |
| **Webcam** | ✓ Sí | ✓ Sí mejorado |
| **Video** | ✓ Sí | ✓ Sí mejorado |
| **Batch** | ✓ Sí | ✓ Sí |
| **ROI** | ✓ Interactiva | ✓ Interactiva |
| **Control confianza** | ✓ Manual en código | ✓ Slider en UI |
| **Identificación facial** | ✓ Sí | ✓ Sí control |
| **Estadísticas reales** | ✓ Log consola | ✓ Panel actualizado |
| **Descarga CSV** | ✓ Manual | ✓ Click descarga |
| **Accesibilidad** | Solo terminal | Desde cualquier navegador |
| **Responsivo** | N/A | ✓ Mobile/Desktop |

---

## 🚀 Próximos Pasos (Opcionales)

### Mejoras futuras
- [ ] Base de datos persistente (SQLite)
- [ ] Historico de sesiones
- [ ] Gráficos estadísticos
- [ ] Múltiples formatos export
- [ ] API autenticación
- [ ] Deploy en servidor

### Personalización posible
- Cambiar colores en `style.css`
- Ajustar sensibilidad en `config.json`
- Agregar más endpoints en `app_backend.py`
- Modificar interfaz en `index.html`

---

## ✨ Conclusión

Se ha creado una **aplicación web profesional y completa** que:

✅ Replica todas las funcionalidades de `example_usage.py`
✅ Proporciona una interfaz intuitiva y moderna
✅ Maneja webcam, video y batch processing
✅ Incluye identificación facial avanzada
✅ Permite seleccionar ROI interactivamente
✅ Exporta datos a CSV automáticamente
✅ Es responsive (funciona en mobile y desktop)
✅ Incluye documentación completa

**¡Listo para usar! 🎉**

---

## 📞 Soporte

Para problemas específicos, consulta:
1. **Log de navegador** (F12)
2. **Terminal del backend** (app_backend.py)
3. **README.md** en `/web/`
4. **INICIO_RAPIDO.md** para Windows

---

**Versión**: 1.0.0
**Actualizado**: 2024
**Estado**: ✅ Completo y funcional
