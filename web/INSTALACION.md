# 📦 GUÍA DE INSTALACIÓN Y EJECUCIÓN

## ✅ Paso 1: Verificar Requisitos

### Python
```powershell
python --version
# Debe mostrar Python 3.8+
```

### pip
```powershell
pip --version
# Debe mostrar versión de pip
```

## ✅ Paso 2: Navegar a Carpeta Web

**Opción A: Desde terminal**
```powershell
cd "C:\Users\Ivan Ramiro Suarez\Desktop\Octavo semestre\Inteligencia Artificial II\Deteccion de personas\web"
```

**Opción B: Desde explorador**
1. Abre Explorador de archivos
2. Ve a la carpeta `web`
3. Clic derecho > "Abrir PowerShell aquí"

## ✅ Paso 3: Instalar Dependencias

```powershell
pip install -r requirements.txt
```

Instalará:
- Flask 2.3.3
- Flask-CORS 4.0.0
- python-dotenv 1.0.0

## ✅ Paso 4: Verificar Modelos

### YOLO
El modelo `yolov8n.pt` debe estar en:
```
Deteccion de personas/yolov8n.pt
```

Si **no lo tienes**:
```powershell
cd ..\python
python download_models.py
cd ..\web
```

### Face Recognition
Ya incluido en `person_detector.py`

## ✅ Paso 5: Ejecutar Backend

**Opción A: Script automático (RECOMENDADO)**
```powershell
.\start.bat
```

Se abrirá automáticamente en navegador.

**Opción B: Manual**
```powershell
python app_backend.py
```

Verás:
```
============================================================
  BACKEND - DETECTOR DE PERSONAS CON YOLO
============================================================
✓ API disponible en: http://localhost:5000/api
✓ Frontend abre en: http://localhost:5000/web/index.html
✓ Presiona Ctrl+C para salir
============================================================

Inicializando detector YOLO...
 * Running on http://0.0.0.0:5000
```

## ✅ Paso 6: Abrir en Navegador

```
http://localhost:5000/web/index.html
```

O ejecuta en terminal:
```powershell
start "http://localhost:5000/web/index.html"
```

## ✅ Paso 7: Usar la Aplicación

1. Selecciona modo (**📷 Webcam** recomendado)
2. Presiona **▶️ Iniciar**
3. Permite acceso a cámara
4. Ver estadísticas en tiempo real
5. Presiona **⏹️ Detener**
6. Descarga **💾 CSV**

---

## 🛠️ Solución de Problemas

### Error: "Port 5000 already in use"

**Encontrar proceso:**
```powershell
netstat -ano | findstr :5000
```

**Matar proceso:**
```powershell
taskkill /PID <PID> /F
```

**Usar otro puerto:**
1. Edita `app_backend.py` (línea final):
   ```python
   app.run(host='0.0.0.0', port=5001)  # Cambiar 5000 a 5001
   ```
2. Edita `app.js`:
   ```javascript
   const API_BASE = 'http://localhost:5001/api';  // Cambiar puerto
   ```

### Error: "Module not found: flask"

```powershell
pip install flask flask-cors
```

### Error: "Modelo no encontrado"

```powershell
cd ..\python
python download_models.py
```

### Webcam no funciona

- Verifica permisos de Windows
- Intenta otro navegador
- Reinicia navegador

### Backend tarda mucho en iniciar

Normal - carga modelos YOLO (primera vez especialmente lenta). Espera 30-60 segundos.

---

## 📋 Estructura de Carpetas

```
Deteccion de personas/
│
├── web/ ............................ ✨ NUEVA APLICACIÓN WEB
│   ├── index.html .................. Frontend
│   ├── style.css ................... Estilos
│   ├── app.js ...................... Lógica JavaScript
│   ├── app_backend.py .............. Backend Flask
│   ├── config.json ................. Configuración
│   ├── requirements.txt ............ Dependencias
│   ├── start.bat ................... Launcher Windows
│   ├── start.sh .................... Launcher Unix
│   ├── start.py .................... Launcher Python
│   ├── README.md ................... Documentación
│   ├── INICIO_RAPIDO.md ............ Guía Windows
│   ├── RESUMEN.md .................. Resumen
│   ├── manifest.html ............... Archivo info
│   └── uploads/ .................... Carpeta videos
│
├── python/ .........................  Código existente
│   ├── person_detector.py ......... Main detector
│   ├── example_usage.py ........... Script original
│   ├── requirements.txt ........... Deps Python
│   └── ...
│
├── android_app/ .................... App Android
├── yolov8n.pt ...................... Modelo YOLO
├── config.json ..................... Config general
├── README.md ....................... Doc general
└── ...
```

---

## 🎯 Checklist Final

Antes de usar, verifica:

- [ ] Python 3.8+ instalado
- [ ] `pip install -r requirements.txt` ejecutado
- [ ] Files en `/web/` creados:
  - [ ] index.html
  - [ ] style.css
  - [ ] app.js
  - [ ] app_backend.py
  - [ ] config.json
  - [ ] requirements.txt
- [ ] yolov8n.pt existe en raíz del proyecto
- [ ] person_detector.py existe en `/python/`
- [ ] Backend ejecutado: `python app_backend.py`
- [ ] Navegador abierto: `http://localhost:5000/web/index.html`
- [ ] Logger muestra "Conexión al backend establecida"
- [ ] Modo seleccionado y ▶️ Iniciar funciona

---

## 🚀 Comandos Rápidos

**Empezar desde cero:**
```powershell
cd "Deteccion de personas\web"
pip install -r requirements.txt
python app_backend.py
# Navegador: http://localhost:5000/web/index.html
```

**Próximas veces:**
```powershell
cd "Deteccion de personas\web"
.\start.bat
```

**Linux/Mac:**
```bash
cd "Deteccion de personas/web"
chmod +x start.sh
./start.sh
```

---

## 💡 Tips de Ejecución

1. **Mantén terminal abierta** - No cierres la ventana while(backend running)
2. **Espera a "Running"** - El modelo tarda en cargar primera vez
3. **Usa Chrome** - Mejor soporte para webcam
4. **Permite cámara** - Acepta permisos cuando pida acceso
5. **Monitorea logs** - Terminal muestra errores útiles
6. **F12 en navegador** - Ver logs JavaScript si algo falla

---

## 🎓 Primer Uso Completo

```
TERMINAL 1 (Backend):
$ cd "Deteccion de personas\web"
$ pip install -r requirements.txt
$ python app_backend.py
→ Verás "Running on http://0.0.0.0:5000"

NAVEGADOR (Nueva pestaña):
→ Abre: http://localhost:5000/web/index.html
→ Verás interfaz web con 3 opciones

APLICACIÓN WEB:
1. Haz clic en: 📷 Webcam
2. Presiona: ▶️ Iniciar
3. Permite acceso a cámara
4. Ver estadísticas en tiempo real
5. Presiona: ⏹️ Detener
6. Presiona: 💾 Descargar CSV
→ Archivo descargado a tu carpeta Descargas

¡LISTO! 🎉
```

---

## 📞 Soporte Rápido

| Problema | Solución |
|----------|----------|
| Port 5000 in use | `taskkill /PID <PID> /F` |
| Module flask not found | `pip install flask flask-cors` |
| Modelo no encontrado | `cd python && python download_models.py` |
| Cámara no funciona | Verificar permisos Windows |
| Backend lento | Es normal - espera carga |
| Logs no muestran nada | Usa terminal de verdad, no editor |

---

## ✨ ¡Listo!

Sigue estos pasos y tendrás la aplicación web funcionando en minutos.

**Estado**: ✅ COMPLETO
**Tiempo estimado**: 5 minutos
**Dificultad**: ⭐ Muy fácil
