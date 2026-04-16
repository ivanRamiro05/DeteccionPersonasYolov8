# 🚀 Inicio Rápido - Windows

## Opción 1: Click y Listo (Más fácil) ⭐

### Paso 1: Abrir terminal en la carpeta web

1. Abre el Explorador de archivos
2. Navega hasta: `Deteccion de personas > web`
3. Haz clic de derecha en una zona vacía
4. Selecciona **"Abrir en Terminal"** o **"Abrir PowerShell aquí"**

O simplemente haz clic en la barra de direcciones y copia-pega:
```
C:\Users\Ivan Ramiro Suarez\Desktop\Octavo semestre\Inteligencia Artificial II\Deteccion de personas\web
```

### Paso 2: Ejecutar el script

**OPCIÓN A - Script automático (Recomendado):**
```powershell
.\start.bat
```

O haz doble clic en `start.bat` desde el explorador.

**OPCIÓN B - Python directo:**
```powershell
python app_backend.py
```

### Paso 3: Abrir navegador

La aplicación se abre automáticamente, o manualmente:
- Abre navegador (Chrome, Firefox, Edge)
- Ve a: `http://localhost:5000/web/index.html`

¡Listo! 🎉

---

## Opción 2: Paso a Paso (Si algo falla)

### Verificar que tienes todo

1. **Python instalado:**
   ```powershell
   python --version
   ```
   Debe mostrar: `Python 3.x.x`

2. **pip funcionando:**
   ```powershell
   pip --version
   ```

3. **Modelo YOLO descargado:**
   Debe existir: `Deteccion de personas\yolov8n.pt`
   
   Si no, descárgalo:
   ```powershell
   cd ..\python
   python download_models.py
   cd ..\web
   ```

### Instalar requisitos

```powershell
pip install -r requirements.txt
```

Debe instalar:
- Flask
- Flask-CORS

### Ejecutar el backend

```powershell
python app_backend.py
```

Verás:
```
============================================================
  BACKEND - DETECTOR DE PERSONAS CON YOLO
============================================================
✓ API disponible en: http://localhost:5000
✓ Frontend abre en: http://localhost:5000/web/index.html
✓ Presiona Ctrl+C para salir
============================================================

Inicializando detector YOLO...
 * Running on http://0.0.0.0:5000
```

### Abrir navegador

Abre una nueva terminal (sin cerrar la anterior) y ejecuta:

**PowerShell:**
```powershell
start "http://localhost:5000/web/index.html"
```

**Cmd:**
```cmd
start http://localhost:5000/web/index.html
```

O simplemente copia en navegador:
```
http://localhost:5000/web/index.html
```

---

## 🎯 Primer Uso - Checklist

- [ ] Backend ejecutándose (terminal muestra "Running on http://0.0.0.0:5000")
- [ ] Navegador abierto en `http://localhost:5000/web/index.html`
- [ ] Interfaz web visible (botones, panels, etc.)
- [ ] Log muestra: "Sistema listo"
- [ ] Log muestra: "Conexión al backend establecida"

Si todo ✓, estás listo para usar la aplicación.

---

## ⚠️ Problemas Comunes

### Terminal no se abre con "Git Bash"
- Usa PowerShell en su lugar
- O haz clic derecho > "Más opciones" en Windows 11

### "Port 5000 already in use"
El puerto está ocupado. Opciones:

**A) Matar proceso:**
```powershell
netstat -ano | findstr :5000
taskkill /PID <PID> /F
```

**B) Usar otro puerto:**
Edita `app_backend.py` línea final:
```python
app.run(host='0.0.0.0', port=5001, debug=True)  # Cambiar 5000 a 5001
```

Y en `app.js`:
```javascript
const API_BASE = 'http://localhost:5001/api';  // Cambiar puerto aquí
```

### "ModuleNotFoundError: No module named 'flask'"
```powershell
pip install flask flask-cors
```

### "Error: Modelo no encontrado"
Descarga el modelo:
```powershell
cd ..\python
python download_models.py
```

### Webcam no funciona
- Verifica permisos de Windows para el navegador
- Intenta otro navegador
- Reinicia el navegador

### Backend lento
- Espera a que cargue los modelos (primero y lento)
- Reduce confianza en la app web
- Usa `yolov8n.pt` (ya lo estás usando - es el más ligero)

---

## 🔄 Próximas ejecuciones

Una vez todes listos:

```powershell
cd "Deteccion de personas\web"
.\start.bat
```

O en PowerShell:
```powershell
python app_backend.py
```

---

## 📱 Interfaces Disponibles

- **Webcam**: Tiempo real con identificación
- **Video**: Procesar archivos con ROI personalizada
- **Batch**: 300 frames automáticos

Selecciona en la 🌐 web al comenzar.

---

## 💡 Tips

1. Usa **GPU** si tienes NVIDIA:
   ```powershell
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
   ```

2. Para **mejor rendimiento**, cierra otras aplicaciones pesadas

3. En **Dev Tools (F12)** ves logs de JavaScript

4. En la **terminal** ves logs de Python

---

## 🎓 Ejemplo Completo

```powershell
# Terminal 1: Backend
cd Deteccion\ de\ personas\web
python app_backend.py

# Terminal 2: O en navegador
start http://localhost:5000/web/index.html

# En navegador:
# 1. Selecciona "Webcam"
# 2. Presiona "Iniciar"
# 3. Permite acceso a cámara
# 4. Ver estadísticas en tiempo real
# 5. Presiona "Detener"
# 6. Descargar CSV
```

**¡Listo!** 🎉

---

## 🆘 Soporte

Si persiste el error:
1. Verifica Python: `python --version`
2. Verifica pip: `pip --version`
3. Reinstala requisitos: `pip install --upgrade -r requirements.txt`
4. Reinicia la terminal
5. Intenta nuevamente

**Terminal útil:**
```powershell
# Ver procesos Python
tasklist | findstr python

# Ver puertos en uso
netstat -ano | findstr LISTENING

# Limpiar pip cache
pip cache purge
pip install -r requirements.txt
```
