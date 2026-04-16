#!/bin/bash
# Script de configuración rápida para el proyecto

echo "=== SETUP RÁPIDO - SISTEMA DE DETECCIÓN DE PERSONAS ==="

# Verificar Python
echo "Verificando Python..."
python --version

# Crear entorno virtual
echo "Creando entorno virtual..."
python -m venv venv

# Activar entorno virtual
if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
    source venv/Scripts/activate
else
    source venv/bin/activate
fi

# Instalar dependencias
echo "Instalando dependencias Python..."
cd python
pip install --upgrade pip
pip install -r requirements.txt

echo ""
echo "=== INSTALACIÓN COMPLETADA ==="
echo ""
echo "Próximos pasos:"
echo "1. Ejecutar: python example_usage.py"
echo "2. Seleccionar opción 1 (webcam) o 2 (video)"
echo "3. Convertir modelo: python model_converter.py"
echo "4. Compilar APK con Android Studio"
echo ""
echo "Para convertir el modelo a TensorFlow Lite:"
echo "  python model_converter.py"
echo ""
echo "Para ejecutar con webcam:"
echo "  python example_usage.py"
