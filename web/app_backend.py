"""
Backend Flask para Detector de Personas con YOLO
Proporciona API REST para:
- Detección en tiempo real (webcam)
- Procesamiento de videos
- Identificación facial
- Exportación de datos
"""

import os
import sys
import json
import base64
import cv2
import numpy as np
from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
from datetime import datetime
import io
from pathlib import Path

# Agregar ruta del proyecto
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

try:
    from python.person_detector import PersonCounterROI
    print("✓ PersonCounterROI importado correctamente")
except ImportError as e:
    print(f"✗ Error importando PersonCounterROI: {e}")
    print("Asegúrate de que person_detector.py está en la carpeta python/")

# ===================================
# CONFIGURACIÓN DE FLASK
# ===================================
app = Flask(__name__)
CORS(app)

# Configuración
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB max
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Variables globales
detector_instance = None
current_detections = []

# ===================================
# INICIALIZACIÓN
# ===================================
def init_detector(confidence=0.45, use_face_recognition=True):
    """Inicializar detector YOLO con parámetros"""
    global detector_instance
    
    try:
        model_path = os.path.join(
            os.path.dirname(__file__), 
            '..',
            'yolov8n.pt'
        )
        
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Modelo no encontrado: {model_path}")
        
        detector_instance = PersonCounterROI(
            model_path=model_path,
            confidence_threshold=confidence,
            use_face_recognition=use_face_recognition,
            csv_output_path=None
        )
        
        return True
    except Exception as e:
        print(f"Error inicializando detector: {e}")
        return False

# ===================================
# RUTAS API
# ===================================

@app.route('/api/health', methods=['GET'])
def health():
    """Health check"""
    return jsonify({'status': 'ok', 'message': 'Backend activo'})

@app.route('/api/detect', methods=['POST'])
def detect():
    """
    Detectar personas en una imagen
    
    Body JSON:
    {
        "image": "base64_image",
        "confidence": 0.45,
        "use_face_recognition": true,
        "mode": "webcam|batch|video"
    }
    """
    try:
        data = request.json
        
        # Decodificar imagen
        image_data = data.get('image', '').split(',')[-1]
        image_bytes = base64.b64decode(image_data)
        nparr = np.frombuffer(image_bytes, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if frame is None:
            return jsonify({'error': 'Imagen inválida'}), 400
        
        # Actualizar parámetros del detector
        confidence = float(data.get('confidence', 0.45))
        use_face = data.get('use_face_recognition', True)
        
        if detector_instance is None:
            if not init_detector(confidence, use_face):
                return jsonify({'error': 'Error inicializando detector'}), 500
        
        # Detectar
        results = detector_instance.detect_and_count(frame)
        
        # Preparar respuesta
        response = {
            'count_in_roi': results.get('count_in_roi', 0),
            'total_counted': results.get('total_counted', 0),
            'face_count': len(detector_instance.face_encodings_db) if hasattr(detector_instance, 'face_encodings_db') else 0,
            'fps': results.get('fps', 0),
            'detections': results.get('detections', []),
            'roi_points': results.get('roi_points', [])
        }
        
        return jsonify(response)
        
    except Exception as e:
        print(f"Error en detección: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/upload-video', methods=['POST'])
def upload_video():
    """Subir video para procesamiento"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No se envió archivo'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'Nombre de archivo vacío'}), 400
        
        # Guardar archivo
        filename = f"video_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4"
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)
        
        print(f"✓ Video subido: {filepath}")
        
        return jsonify({
            'status': 'ok',
            'filepath': filepath,
            'filename': filename,
            'message': 'Video subido correctamente'
        })
        
    except Exception as e:
        print(f"Error subiendo video: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/get-frame', methods=['POST'])
def get_frame():
    """Obtener primer frame de un video"""
    try:
        data = request.json
        video_path = data.get('video_path')
        
        if not video_path or not os.path.exists(video_path):
            return jsonify({'error': 'Video no encontrado'}), 404
        
        # Capturar primer frame
        cap = cv2.VideoCapture(video_path)
        ret, frame = cap.read()
        cap.release()
        
        if not ret:
            return jsonify({'error': 'No se pudo leer el video'}), 400
        
        # Redimensionar si es muy grande
        h, w = frame.shape[:2]
        if w > 1280:
            scale = 1280 / w
            frame = cv2.resize(frame, (1280, int(h * scale)))
        
        # Codificar a JPEG
        _, buffer = cv2.imencode('.jpg', frame)
        img_bytes = base64.b64encode(buffer).decode()
        
        return jsonify({
            'status': 'ok',
            'frame': f"data:image/jpeg;base64,{img_bytes}",
            'width': frame.shape[1],
            'height': frame.shape[0]
        })
        
    except Exception as e:
        print(f"Error obteniendo frame: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/process-video', methods=['POST'])
def process_video():
    """Procesar video completo con ROI"""
    try:
        data = request.json
        confidence = float(data.get('confidence', 0.45))
        use_face = data.get('use_face_recognition', True)
        roi_points = data.get('roi_points', [])
        
        # Buscar último video subido
        videos = sorted([f for f in os.listdir(UPLOAD_FOLDER) if f.startswith('video_')])
        if not videos:
            return jsonify({'error': 'No hay videos para procesar'}), 400
        
        video_path = os.path.join(UPLOAD_FOLDER, videos[-1])
        
        # Inicializar detector
        if not init_detector(confidence, use_face):
            return jsonify({'error': 'Error inicializando detector'}), 500
        
        # Establecer ROI
        if roi_points and len(roi_points) >= 3:
            roi_array = np.array(roi_points, dtype=np.int32)
            detector_instance.set_roi_zone(roi_array)
        
        # Procesar video
        cap = cv2.VideoCapture(video_path)
        if not cap.isOpened():
            return jsonify({'error': 'No se pudo abrir el video'}), 400
        
        all_results = {
            'total_counted': 0,
            'count_in_roi': 0,
            'face_count': 0,
            'frames_processed': 0,
            'detections': []
        }
        
        frame_count = 0
        max_frames = 1000  # Limitar procesamiento
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Detectar
                results = detector_instance.detect_and_count(frame)
                
                all_results['total_counted'] = results.get('total_counted', 0)
                all_results['count_in_roi'] = results.get('count_in_roi', 0)
                all_results['frames_processed'] += 1
                
                frame_count += 1
                if frame_count >= max_frames:
                    break
                
                # Mostrar progreso
                if frame_count % 30 == 0:
                    print(f"Procesando frame {frame_count}...")
        
        finally:
            cap.release()
        
        all_results['face_count'] = len(detector_instance.face_encodings_db) if hasattr(detector_instance, 'face_encodings_db') else 0
        
        print(f"✓ Video procesado: {all_results}")
        
        return jsonify({
            'status': 'ok',
            **all_results
        })
        
    except Exception as e:
        print(f"Error procesando video: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/export-csv', methods=['POST'])
def export_csv():
    """Exportar detecciones a CSV"""
    try:
        data = request.json
        filename = data.get('filename', 'detecciones.csv')
        detections = data.get('detections', [])
        
        if not filename.endswith('.csv'):
            filename += '.csv'
        
        # Crear CSV
        csv_content = "frame,total_counted,count_in_roi,face_count,fps\n"
        
        for idx, det in enumerate(detections):
            csv_content += (
                f"{idx},"
                f"{det.get('total_counted', 0)},"
                f"{det.get('count_in_roi', 0)},"
                f"{det.get('face_count', 0)},"
                f"{det.get('fps', 0)}\n"
            )
        
        # Enviar como descarga
        bytes_io = io.BytesIO(csv_content.encode())
        
        return send_file(
            bytes_io,
            mimetype='text/csv',
            as_attachment=True,
            download_name=filename
        )
        
    except Exception as e:
        print(f"Error exportando CSV: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/stats', methods=['GET'])
def get_stats():
    """Obtener estadísticas generales"""
    try:
        if detector_instance is None:
            stats = {
                'total_detected': 0,
                'face_count': 0,
                'active': False
            }
        else:
            stats = {
                'total_detected': getattr(detector_instance, 'person_count_total', 0),
                'face_count': len(getattr(detector_instance, 'face_encodings_db', {})),
                'active': True
            }
        
        return jsonify(stats)
        
    except Exception as e:
        print(f"Error obteniendo stats: {e}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/reset', methods=['POST'])
def reset():
    """Reiniciar detector"""
    global detector_instance
    
    try:
        if detector_instance:
            detector_instance = None
        
        # Limpiar uploads si es necesario
        # for file in os.listdir(UPLOAD_FOLDER):
        #     os.remove(os.path.join(UPLOAD_FOLDER, file))
        
        return jsonify({'status': 'ok', 'message': 'Detector reiniciado'})
        
    except Exception as e:
        print(f"Error reiniciando: {e}")
        return jsonify({'error': str(e)}), 500


# ===================================
# MANEJO DE ERRORES
# ===================================
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Ruta no encontrada'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Error interno del servidor'}), 500

# ===================================
# MAIN
# ===================================
if __name__ == '__main__':
    print("\n" + "="*70)
    print("  BACKEND - DETECTOR DE PERSONAS CON YOLO")
    print("="*70)
    print("✓ API disponible en: http://localhost:5000")
    print("✓ Frontend abre en: http://localhost:5000/web/index.html")
    print("✓ Presiona Ctrl+C para salir")
    print("="*70 + "\n")
    
    # Inicializar detector
    print("Inicializando detector YOLO...")
    init_detector()
    
    # Iniciar servidor
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True,
        use_reloader=False
    )
