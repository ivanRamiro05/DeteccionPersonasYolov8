#!/bin/bash
# Script de inicio para Linux/Mac
# Detector de Personas - Aplicación Web

echo ""
echo "============================================================"
echo "  Detector de Personas - Aplicación Web"
echo "============================================================"
echo ""

# Verificar Python
if ! command -v python3 &> /dev/null; then
    echo "Error: Python3 no está instalado"
    exit 1
fi

# Cambiar a directorio web
cd "$(dirname "$0")"

# Instalar requisitos
echo "Instalando dependencias..."
pip3 install -q -r requirements.txt

clear

echo ""
echo "============================================================"
echo "  Iniciando Backend - Detector de Personas"
echo "============================================================"
echo ""
echo "  API Backend:  http://localhost:5000/api"
echo "  Interfaz:     http://localhost:5000/web/index.html"
echo ""
echo "  Presiona Ctrl+C para salir"
echo ""
echo "============================================================"
echo ""

# Intentar abrir navegador
if command -v xdg-open &> /dev/null; then
    xdg-open "http://localhost:5000/web/index.html" &
elif command -v open &> /dev/null; then
    open "http://localhost:5000/web/index.html" &
fi

# Iniciar backend Python
python3 app_backend.py
