# Guía Completa: Compilación de APK para Android

## Requisitos Previos

### Instalación de Android Studio
1. Descargar de: https://developer.android.com/studio
2. Instalador oficial para Windows/Mac/Linux

### Requisitos del Sistema
- **RAM**: Mínimo 8GB (recomendado 16GB)
- **Espacio**: 5GB para Android Studio + SDKs
- **Procesador**: Intel i5 o superior
- **JDK**: 11 o superior (incluido con Android Studio)

### Dispositivo Android
- **Versión**: Android 7.0 o superior (API level 24+)
- **Espacio libre**: 50MB para la aplicación
- **USB Debugging**: Habilitado

## Paso 1: Preparar el Modelo

```bash
# En la carpeta python/
python model_converter.py

# Esto genera:
# - yolov8n.tflite (el modelo que necesitamos)
# - yolov8n_int8.tflite (versión cuantizada, opcional pero recomendada)
```

**Tamaños de archivos esperados:**
- `yolov8n.tflite`: ~6.3 MB
- `yolov8n_int8.tflite`: ~1.6 MB (cuantizado)

## Paso 2: Preparar Carpeta del Proyecto Android

```
android_app/
└── app/
    ├── src/
    │   └── main/
    │       ├── assets/
    │       │   └── yolov8n.tflite          ← COPIAR AQUÍ
    │       ├── AndroidManifest.xml
    │       ├── java/
    │       │   └── com/deteccion/personas/
    │       │       ├── PersonDetector.java
    │       │       ├── MainActivity.java
    │       │       ├── CameraActivity.java
    │       │       └── StatsActivity.java
    │       └── res/
    │           ├── layout/
    │           │   ├── activity_main.xml
    │           │   ├── activity_camera.xml
    │           │   └── activity_stats.xml
    │           ├── values/
    │           │   ├── colors.xml
    │           │   ├── dimens.xml
    │           │   └── strings.xml
    │           └── drawable/
    │               ├── ic_launcher.xml
    │               ├── button_background.xml
    │               └── card_background.xml
    └── build.gradle
```

### Crear archivos de recursos faltantes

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

**res/values/dimens.xml**
```xml
<?xml version="1.0" encoding="utf-8"?>
<resources>
    <dimen name="text_size_large">18sp</dimen>
    <dimen name="text_size_normal">16sp</dimen>
    <dimen name="text_size_small">14sp</dimen>
    <dimen name="padding_normal">16dp</dimen>
    <dimen name="padding_small">8dp</dimen>
    <dimen name="button_height">56dp</dimen>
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
    <string name="camera_permission">Se requiere permiso de cámara</string>
    <string name="set_roi">Establecer ROI</string>
    <string name="reset">Resetear</string>
</resources>
```

**res/drawable/button_background.xml**
```xml
<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <solid android:color="@color/primary"/>
    <corners android:radius="4dp"/>
</shape>
```

**res/drawable/card_background.xml**
```xml
<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android">
    <solid android:color="#1E1E1E"/>
    <corners android:radius="8dp"/>
</shape>
```

## Paso 3: Abrir en Android Studio

1. Abrir Android Studio
2. `File` → `Open`
3. Seleccionar la carpeta `android_app/`
4. Esperar a que Gradle sincronice (5-10 minutos)

## Paso 4: Configurar SDK (si es necesario)

1. `Tools` → `SDK Manager`
2. Ir a `SDK Platforms`
3. Instalar:
   - Android 14 (API level 34)
   - Android 7.0 (API level 24) - Mínimo
4. Ir a `SDK Tools`
5. Instalar:
   - Android SDK Build-Tools 34
   - Android Emulator (opcional)
   - Android SDK Platform-Tools

## Paso 5: Conectar Dispositivo

### Opción A: Dispositivo Físico
```bash
# Verificar conexión
adb devices

# Debe mostrar:
# List of attached devices
# XXXXX  device
```

Si no aparece:
1. Habilitar "USB Debugging" en Opciones de Desarrollador
2. Desconectar y reconectar USB
3. Aceptar permiso en el dispositivo

### Opción B: Emulador
1. `Tools` → `Device Manager`
2. `Create Device`
3. Seleccionar: Pixel 4a, Android 14, x86_64
4. Presionar Play para iniciar

## Paso 6: Compilar APK

### Opción A: Modo Debug (más rápido)
```
Build → Build Bundle(s) / APK(s) → Build APK(s)
```

Se genera en: `app/build/outputs/apk/debug/app-debug.apk`

### Opción B: Modo Release (para distribución)
```
Build → Generate Signed Bundle / APK
→ APK
→ Create New Keystore
  - Contraseña: (crear una segura)
  - Alias: PersonCounter
  - Contraseña: (misma que arriba)
  - Nombre: John Doe
  - Organización: IA-II
  - País: CO
```

Se genera en: `app/release/app-release.apk`

## Paso 7: Instalar en Dispositivo

### Desde Android Studio
1. Conectar dispositivo
2. `Run` → `Run 'app'`
3. Seleccionar dispositivo
4. Presionar OK

### Desde línea de comandos
```bash
# Device
adb install app/build/outputs/apk/debug/app-debug.apk

# Emulator
emulator -avd Pixel_4a &
adb install app/build/outputs/apk/debug/app-debug.apk
```

### Verificar instalación
```bash
adb shell pm list packages | grep deteccion
```

## Paso 8: Ejecutar la Aplicación

1. Desbloquear dispositivo
2. Ir a `Aplicaciones` → `Person Counter`
3. Presionar "Iniciar Cámara"
4. Acepta permiso de cámara
5. Dibuja ROI en pantalla (opcional)

## Solución de Problemas

### Error: "Could not load model"
```
1. Verificar que yolov8n.tflite existe en assets/
2. Verificar ruta en PersonDetector.java:
   ByteBuffer modelBuffer = FileUtil.loadMappedFile(context, MODEL_NAME);
3. Limpiar build: Build → Clean Project
```

### Error: "Permission Denied"
```
1. Verificar AndroidManifest.xml tiene:
   <uses-permission android:name="android.permission.CAMERA" />
2. Habilitar USB Debugging en dispositivo
3. Ejecutar: adb kill-server && adb start-server
```

### Error: "Gradle sync failed"
```
1. Build → Clean Project
2. File → Invalidate Caches / Restart
3. Build → Rebuild Project
```

### FPS Bajo
```
1. Usar modelo más pequeño: yolov8n (nano)
2. Reducir resolución entrada: 320x320
3. Habilitar GPU Delegate (automático)
4. Aumentar confidence threshold en PersonDetector.java:
   private static final float CONFIDENCE_THRESHOLD = 0.6f;
```

### Crash: "Null pointer exception"
```
1. Verificar que la cámara está inicializada
2. Esperar a que el modelo cargue
3. Ver logcat: View → Tool Windows → Logcat
```

## Compilación desde Línea de Comandos (Avanzado)

```bash
cd android_app

# Limpiar
./gradlew clean

# Compilar APK debug
./gradlew assembleDebug

# Compilar APK release
./gradlew assembleRelease

# Instalar y ejecutar
./gradlew installDebug
```

## Distribución del APK

### Generar APK Release

1. `File` → `New` → `Build` → `Generate Signed APK`
2. Configurar firmas digitales
3. Seleccionar `release` build type
4. Presionar `Finish`

El APK se genera en: `app/release/app-release.apk`

### Subir a Play Store

1. Crear cuenta en Google Play Developer (pago único: $25)
2. Crear nueva aplicación
3. Subir APK release
4. Llenar información de la app
5. Esperar revisión (24-48 horas)

## Opciones de Compilación

### Modo Debug (desarrollo)
- Tamaño: 45-50 MB
- Incluye símbolos de depuración
- Rendimiento: Normal

### Modo Release (distribución)
- Tamaño: 12-15 MB (con ProGuard)
- Optimizado
- Rendimiento: +20% más rápido

## Personalización del APK

### Cambiar nombre de la app
`android/app/src/main/AndroidManifest.xml`
```xml
android:label="Mi Detector de Personas"
```

### Cambiar icono
1. Colocar imagen (512x512) en `res/drawable/ic_launcher.png`
2. O usar Asset Studio:
   `File` → `New` → `Image Asset`

### Cambiar colores
`res/values/colors.xml`
```xml
<color name="primary">#FF5722</color>  <!-- Naranja -->
```

## Verificación Final

Antes de compilar, verificar:
- [ ] Model file (yolov8n.tflite) en `assets/`
- [ ] AndroidManifest.xml con permisos correctos
- [ ] build.gradle con dependencias correctas
- [ ] Todas las clases Java importadas
- [ ] Layouts XML bien formados
- [ ] Permisos de cámara en AndroidManifest.xml
- [ ] Recursos (strings, colors, dimens) completos

## Métricas de Compilación Esperadas

| Métrica | Valor |
|---------|-------|
| Tamaño APK (debug) | 45-50 MB |
| Tamaño APK (release) | 12-15 MB |
| Tiempo compilación | 3-5 minutos |
| Tiempo inicialización app | 2-3 segundos |
| Memoria RAM | 150-250 MB |
| FPS promedio | 25-35 |

---

**Última actualización**: 2024
