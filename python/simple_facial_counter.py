"""
Script simple: Contador con Identificación Facial
Uso básico del sistema de reconocimiento facial
"""

import cv2
from person_detector import PersonCounterROI
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def simple_webcam_counter():
    """
    Demostración simple: Usar webcam y definir ROI predeterminada
    """
    
    logger.info("\n" + "="*60)
    logger.info("CONTADOR SIMPLE CON IDENTIFICACION FACIAL")
    logger.info("="*60 + "\n")
    
    # Crear detector CON reconocimiento facial
    detector = PersonCounterROI(
        model_path="yolov8n.pt",
        confidence_threshold=0.45,
        use_face_recognition=True  # ← Activar reconocimiento facial
    )
    
    # Definir zona de conteo (predeterminada)
    # Ajusta estos valores según tu cámara
    roi_points = [
        (200, 150),   # Arriba-izquierda
        (600, 150),   # Arriba-derecha
        (700, 400),   # Abajo-derecha
        (100, 400)    # Abajo-izquierda
    ]
    detector.set_roi_zone(roi_points)
    
    logger.info(f"✓ Detector inicializado")
    logger.info(f"✓ ROI definida con {len(roi_points)} puntos")
    logger.info(f"✓ Reconocimiento facial: ACTIVO\n")
    
    # Iniciar captura
    cap = cv2.VideoCapture(0)
    
    if not cap.isOpened():
        logger.error("No se pudo abrir la cámara")
        return
    
    frame_count = 0
    logger.info("Procesando frames... Presiona 'q' para salir\n")
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Detectar y contar
            results = detector.detect_and_count(frame)
            
            # Visualizar
            h, w = frame.shape[:2]
            annotated = frame.copy()
            
            # Dibujar ROI
            roi_array = np.array(roi_points, dtype=np.int32)
            cv2.polylines(annotated, [roi_array], True, (0, 255, 0), 2)
            
            # Panel de información
            y = 30
            cv2.putText(annotated, f"Personas en zona: {results['count_in_roi']}", 
                       (10, y), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            y += 35
            cv2.putText(annotated, f"TOTAL CONTADAS: {results['total_counted']}", 
                       (10, y), cv2.FONT_HERSHEY_SIMPLEX, 1.5, (0, 255, 255), 3)
            y += 35
            cv2.putText(annotated, f"Rostros identificados: {len(detector.face_encodings_db)}", 
                       (10, y), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (100, 200, 255), 2)
            
            # Dibujar detecciones
            for detect in results['detections']:
                x1, y1, x2, y2 = detect['bbox']
                face_id = detect.get('face_id')
                color = (0, 255, 0) if face_id is not None else (255, 255, 0)
                
                cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)
                cv2.circle(annotated, detect['center'], 8, color, -1)
            
            cv2.imshow('Contador con Facial Recognition', annotated)
            
            frame_count += 1
            if frame_count % 30 == 0:
                logger.info(f"Frames: {frame_count} | Total: {detector.person_count_total} | "
                           f"Rostros: {len(detector.face_encodings_db)}")
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    
    finally:
        cap.release()
        cv2.destroyAllWindows()
        
        logger.info("\n" + "="*60)
        logger.info("RESULTADOS FINALES")
        logger.info("="*60)
        logger.info(f"Total de personas contadas: {detector.person_count_total}")
        logger.info(f"Rostros identificados: {len(detector.face_encodings_db)}")
        logger.info(f"Total de frames: {frame_count}")
        logger.info("="*60 + "\n")


def process_video_file(video_path: str):
    """
    Procesar un archivo de video con identificación facial
    """
    
    logger.info(f"\nProcesando video: {video_path}\n")
    
    # Detector con facial recognition
    detector = PersonCounterROI(
        model_path="yolov8n.pt",
        confidence_threshold=0.45,
        use_face_recognition=True
    )
    
    # ROI predeterminada
    roi_points = [(200, 150), (600, 150), (700, 400), (100, 400)]
    
    # Procesar
    output_path = video_path.replace('.mp4', '_facial.mp4')
    detector.process_video(
        video_path,
        output_path=output_path,
        roi_points=roi_points,
        display=True
    )
    
    logger.info(f"\n✓ Video guardado en: {output_path}")
    logger.info(f"✓ Total personas contadas: {detector.person_count_total}")
    logger.info(f"✓ Rostros identificados: {len(detector.face_encodings_db)}\n")


if __name__ == "__main__":
    import numpy as np
    
    print("\n" + "="*60)
    print("OPCIONES")
    print("="*60)
    print("1. Usar webcam (recomendado)")
    print("2. Procesar archivo de video")
    print("3. Salir")
    print("="*60)
    
    choice = input("\nSelecciona opción: ").strip()
    
    if choice == "1":
        simple_webcam_counter()
    elif choice == "2":
        video = input("Ruta del video: ").strip()
        if video:
            process_video_file(video)
    else:
        print("Saliendo...")
