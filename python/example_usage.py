"""
Script de ejemplo: Detección de personas con ROI interactiva
Permite definir la zona de interés haciendo clic en pantalla
Visualiza: Bounding boxes de personas + Zona de conteo + Contador
"""

import cv2
import numpy as np
from person_detector import PersonCounterROI
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def ask_save_csv(default_filename: str = None) -> str:
    """
    Preguntar al usuario si quiere guardar detecciones en CSV
    
    Args:
        default_filename: Nombre de archivo sugerido
        
    Returns:
        Ruta del archivo CSV o None si no quiere guardar
    """
    while True:
        print("\n" + "="*70)
        print("¿Deseas guardar las detecciones en un archivo CSV?")
        print("="*70)
        print("1. Sí, guardar en CSV")
        print("2. No, solo visualizar")
        print("="*70)
        
        choice = input("\n✓ Selecciona una opción (1 o 2): ").strip()
        
        if choice == "1":
            if default_filename:
                filename = input(f"\n✓ Nombre del archivo [default: {default_filename}]: ").strip()
                if not filename:
                    filename = default_filename
            else:
                filename = input("\n✓ Nombre del archivo a guardar (ej: detecciones.csv): ").strip()
            
            if filename:
                if not filename.endswith('.csv'):
                    filename += '.csv'
                print(f"\n✅ Se guardará en: {filename}")
                return filename
            else:
                print("❌ Debes ingresar un nombre de archivo")
        elif choice == "2":
            print("\n✅ No se guardarán detecciones")
            return None
        else:
            print("❌ Opción inválida, intenta de nuevo")


class InteractiveROISelector:
    """Selector interactivo de ROI con el ratón"""
    
    def __init__(self):
        self.roi_points = []
        self.drawing = False
        self.temp_image = None
        self.image = None
    
    def mouse_callback(self, event, x, y, flags, param):
        """Callback para eventos del ratón"""
        if event == cv2.EVENT_LBUTTONDOWN:
            self.roi_points.append((x, y))
            logger.info(f"✓ Punto {len(self.roi_points)} agregado: ({x}, {y})")
            self.drawing = True
        
        elif event == cv2.EVENT_MOUSEMOVE:
            self.temp_image = self.image.copy()
            if len(self.roi_points) > 0:
                # Dibujar líneas conectadas
                roi_array = np.array(self.roi_points + [(x, y)], dtype=np.int32)
                cv2.polylines(self.temp_image, [roi_array], False, (0, 255, 0), 2)
                
                # Dibujar puntos
                for i, pt in enumerate(self.roi_points):
                    cv2.circle(self.temp_image, pt, 6, (0, 255, 0), -1)
                    cv2.putText(self.temp_image, str(i+1), (pt[0]-10, pt[1]-10),
                              cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
                
                # Punto actual
                cv2.circle(self.temp_image, (x, y), 5, (255, 0, 0), -1)
            
            cv2.imshow('Selecciona ROI (Clic izquierdo) - Tecla ENTER para confirmar', self.temp_image)
        
        elif event == cv2.EVENT_RBUTTONDOWN:
            if len(self.roi_points) > 0:
                self.roi_points.pop()
                logger.info(f"✗ Último punto eliminado. Total: {len(self.roi_points)}")
    
    def select_roi(self, image_path: str = 0):
        """
        Seleccionar ROI desde una imagen o webcam
        
        Args:
            image_path: Ruta de archivo o 0 para webcam
            
        Returns:
            Lista de puntos de la ROI
        """
        if isinstance(image_path, str):
            self.image = cv2.imread(image_path)
        else:
            cap = cv2.VideoCapture(image_path)
            ret, self.image = cap.read()
            cap.release()
        
        if self.image is None:
            logger.error("No se pudo cargar la imagen")
            return None
        
        h, w = self.image.shape[:2]
        if w > 1280:
            scale = 1280 / w
            self.image = cv2.resize(self.image, (1280, int(h * scale)))
        
        self.temp_image = self.image.copy()
        
        cv2.namedWindow('Selecciona ROI (Clic izquierdo) - Tecla ENTER para confirmar')
        cv2.setMouseCallback('Selecciona ROI (Clic izquierdo) - Tecla ENTER para confirmar', 
                           self.mouse_callback)
        
        # Instrucciones
        logger.info("\n" + "="*70)
        logger.info("SELECTOR DE ZONA DE CONTEO (ROI)")
        logger.info("="*70)
        logger.info("✓ Clic izquierdo: Agregar punto a la zona")
        logger.info("✗ Clic derecho: Eliminar último punto")
        logger.info("✓ ENTER: Confirmar y comenzar detección")
        logger.info("✗ ESC: Cancelar")
        logger.info("="*70 + "\n")
        
        cv2.imshow('Selecciona ROI (Clic izquierdo) - Tecla ENTER para confirmar', self.image)
        
        while True:
            key = cv2.waitKey(1) & 0xFF
            if key == 13:  # ENTER
                if len(self.roi_points) >= 3:
                    cv2.destroyAllWindows()
                    logger.info(f"\n✓ ROI confirmada con {len(self.roi_points)} puntos\n")
                    return self.roi_points
                else:
                    logger.warning("⚠ Se necesitan al menos 3 puntos")
            elif key == 27:  # ESC
                cv2.destroyAllWindows()
                logger.info("Cancelado")
                return None


def draw_visualization(frame, results, detector):
    """
    Visualización mejorada con reconocimiento facial, ROI y contador
    """
    annotated = frame.copy()
    h, w = annotated.shape[:2]
    
    # Dibujar zona de conteo (ROI) con relleno semi-transparente
    if hasattr(detector, 'roi_points'):
        roi_overlay = annotated.copy()
        cv2.fillPoly(roi_overlay, [detector.roi_points], (0, 255, 0))
        cv2.addWeighted(roi_overlay, 0.15, annotated, 0.85, 0, annotated)
        
        # Borde de la zona
        cv2.polylines(annotated, [detector.roi_points], True, (0, 255, 0), 3)
        
        # Etiqueta de zona
        cv2.putText(annotated, "ZONA DE CONTEO", (detector.roi_points[0][0] + 5, 
                   detector.roi_points[0][1] - 10),
                   cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
    
    # Dibujar bounding boxes de personas detectadas
    for detect in results['detections']:
        x1, y1, x2, y2 = detect['bbox']
        center = detect['center']
        conf = detect['confidence']
        unique_id = detect.get('unique_id', 'unknown')
        face_id = detect.get('face_id')
        
        # Color: verde si tiene rostro, cyan si no
        color = (0, 255, 0) if face_id is not None else (255, 255, 0)
        
        # Bounding box
        cv2.rectangle(annotated, (x1, y1), (x2, y2), color, 2)
        
        # Círculo en el centro
        cv2.circle(annotated, center, 8, color, -1)
        cv2.circle(annotated, center, 10, color, 2)
        
        # Etiqueta con ID y confianza
        label = f"ID:{unique_id} ({conf*100:.0f}%)"
        if face_id is not None:
            label += f" [F:{face_id}]"
        
        font = cv2.FONT_HERSHEY_SIMPLEX
        font_scale = 0.6
        thickness = 1
        
        # Fondo para el texto
        (text_width, text_height), baseline = cv2.getTextSize(label, font, font_scale, thickness)
        cv2.rectangle(annotated, (x1, y1-25), (x1 + text_width + 5, y1), color, -1)
        cv2.putText(annotated, label, (x1 + 2, y1 - 5), font, font_scale, (255, 255, 255), thickness)
        
        # Indicador de estado
        status = "EN ZONA" if hasattr(detector, 'roi_points') and detector._is_point_in_roi(center) else "FUERA"
        cv2.putText(annotated, status, (x1, y2 + 25), font, 0.5, color, 1)
    
    # Panel de información mejorado
    panel_height = 160
    cv2.rectangle(annotated, (0, 0), (w, panel_height), (0, 0, 0), -1)
    cv2.rectangle(annotated, (0, 0), (w, panel_height), (255, 255, 255), 2)
    
    # Texto del panel
    y_offset = 25
    cv2.putText(annotated, "DETECTOR CON IDENTIFICACION FACIAL", (10, y_offset), 
               cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
    
    y_offset += 35
    cv2.putText(annotated, f"Personas en zona: {results['count_in_roi']}", (10, y_offset), 
               cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 2)
    
    y_offset += 35
    cv2.putText(annotated, f"TOTAL CONTADAS (unico): {results['total_counted']}", (10, y_offset), 
               cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 255), 3)
    
    y_offset += 40
    cv2.putText(annotated, f"Rostros identificados: {len(detector.face_encodings_db)}", (10, y_offset), 
               cv2.FONT_HERSHEY_SIMPLEX, 0.9, (100, 200, 255), 2)
    
    # Panel inferior con instrucciones
    cv2.rectangle(annotated, (0, h-40), (w, h), (50, 50, 50), -1)
    cv2.putText(annotated, "VERDE=Rostro | AMARILLO=Sin rostro | 'q'=Salir", (10, h-10), 
               cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 1)
    
    return annotated


def demo_webcam_mejorado():
    """Demo mejorado con identificación facial - evita contar personas repetidas"""
    logger.info("\n╔" + "="*68 + "╗")
    logger.info("║  CONTADOR DE PERSONAS CON IDENTIFICACION FACIAL                ║")
    logger.info("║  Cada persona se cuenta UNA SOLA VEZ (incluso si vuelve)       ║")
    logger.info("╚" + "="*68 + "╝\n")
    
    # Selector de ROI
    selector = InteractiveROISelector()
    roi_points = selector.select_roi(0)  # Webcam
    
    if roi_points is None:
        logger.info("❌ Operación cancelada")
        return
    
    # Crear detector SIN CSV configurado inicialmente (se guardará en memoria)
    detector = PersonCounterROI(model_path="yolov8n.pt", confidence_threshold=0.45, 
                               use_face_recognition=True,
                               csv_output_path=None)
    detector.set_roi_zone(roi_points)
    
    # Procesar webcam
    logger.info("✓ Iniciando captura desde webcam...")
    logger.info("✓ Sistema de identificación facial: ACTIVO")
    logger.info("✓ Cada persona será identificada por su rostro")
    logger.info("✓ Presiona 'q' para salir\n")
    
    cap = cv2.VideoCapture(0)
    frame_count = 0
    start_time = datetime.now()
    
    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Detectar personas con identificación facial
            results = detector.detect_and_count(frame)
            
            # Visualizar con rostros, zona y bounding boxes
            annotated_frame = draw_visualization(frame, results, detector)
            
            # Mostrar
            cv2.imshow('Detector de Personas - Identificacion Facial', annotated_frame)
            
            # Controlar FPS
            frame_count += 1
            if frame_count % 30 == 0:
                elapsed = (datetime.now() - start_time).total_seconds()
                fps = frame_count / elapsed
                logger.info(f"📊 Frames: {frame_count} | FPS: {fps:.1f} | " +
                           f"Total contadas: {detector.person_count_total} | " +
                           f"Rostros BD: {len(detector.face_encodings_db)}")
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    
    finally:
        cap.release()
        cv2.destroyAllWindows()
        
        elapsed = (datetime.now() - start_time).total_seconds()
        fps = frame_count / elapsed if elapsed > 0 else 0
        
        logger.info("\n╔" + "="*68 + "╗")
        logger.info(f"║  SESIÓN FINALIZADA                                          ║")
        logger.info("╠" + "="*68 + "╣")
        logger.info(f"║  Personas contadas (unicas): {detector.person_count_total:<30}║")
        logger.info(f"║  Rostros identificados: {len(detector.face_encodings_db):<37}║")
        logger.info(f"║  Total frames procesados: {frame_count:<37}║")
        logger.info(f"║  FPS promedio: {fps:<52.1f}║")
        logger.info(f"║  Duración: {elapsed:<57.1f}s║")
        logger.info("╚" + "="*68 + "╝\n")
        
        # Preguntar si guardar en CSV al final
        csv_file = ask_save_csv("detecciones_webcam.csv")
        if csv_file and detector.detection_history:
            detector.export_to_csv(csv_file)


def demo_video(video_path: str):
    """Demo de detección en video guardado"""
    logger.info("=== DETECTOR DE PERSONAS CON ROI ===")
    
    # Selector de ROI
    selector = InteractiveROISelector()
    roi_points = selector.select_roi(video_path)
    
    if roi_points is None:
        logger.info("ROI no configurada. Ejecutando con ROI predeterminada...")
        roi_points = [(200, 150), (600, 150), (700, 400), (100, 400)]
    
    # Crear detector
    detector = PersonCounterROI(model_path="yolov8n.pt", confidence_threshold=0.5)
    
    # Procesar video
    output_video = video_path.replace('.mp4', '_detected.mp4')
    logger.info(f"Procesando video: {video_path}")
    logger.info(f"Guardando en: {output_video}")
    
    detector.process_video(video_path, output_path=output_video, 
                          roi_points=roi_points, display=True)


def demo_batch_processing():
    """Demo de procesamiento por lotes"""
    logger.info("=== PROCESAMIENTO POR LOTES ===")
    
    detector = PersonCounterROI(model_path="yolov8n.pt", confidence_threshold=0.5)
    roi_points = [(200, 150), (600, 150), (700, 400), (100, 400)]
    detector.set_roi_zone(roi_points)
    
    # Procesar múltiples frames
    cap = cv2.VideoCapture(0)
    frame_count = 0
    
    try:
        while frame_count < 300:  # 10 segundos a 30 FPS
            ret, frame = cap.read()
            if not ret:
                break
            
            results = detector.detect_and_count(frame)
            annotated = detector.draw_detections(frame, results)
            
            cv2.imshow('Batch Processing', annotated)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
            
            frame_count += 1
            
            if frame_count % 30 == 0:
                logger.info(f"Frames: {frame_count}, Personas contadas: {detector.person_count_total}")
    
    finally:
        cap.release()
        cv2.destroyAllWindows()
        logger.info(f"Procesamiento completado. Total contado: {detector.person_count_total}")


def main():
    """Menú principal"""
    print("\n" + "="*70)
    print("  CONTADOR DE PERSONAS CON IDENTIFICACION FACIAL")
    print("="*70)
    print("1. Demo con webcam (Recomendado - Identifica por ROSTRO)")
    print("   → Cada persona se cuenta UNA SOLA VEZ")
    print("   → Evita contar múltiples veces a la misma persona")
    print("2. Procesar video guardado con identificación facial")
    print("3. Demo batch processing")
    print("4. Salir")
    print("="*70)
    
    choice = input("\n✓ Selecciona una opción (1-4): ").strip()
    
    if choice == "1":
        demo_webcam_mejorado()
    elif choice == "2":
        video_path = input("Ingresa la ruta del video: ").strip()
        if video_path:
            selector = InteractiveROISelector()
            roi_points = selector.select_roi(video_path)
            
            if roi_points:
                # Crear detector SIN CSV configurado inicialmente
                detector = PersonCounterROI(model_path="yolov8n.pt", confidence_threshold=0.45,
                                          use_face_recognition=True,
                                          csv_output_path=None)
                output_video = video_path.replace('.mp4', '_detected.mp4')
                logger.info(f"Procesando video: {video_path}")
                logger.info(f"Sistema de identificación facial: ACTIVO")
                logger.info(f"Guardando en: {output_video}")
                
                try:
                    detector.process_video(video_path, output_path=output_video, 
                                          roi_points=roi_points, display=True)
                finally:
                    # Preguntar si guardar en CSV al final
                    csv_file = ask_save_csv("detecciones_video.csv")
                    if csv_file and detector.detection_history:
                        detector.export_to_csv(csv_file)
    elif choice == "3":
        logger.info("==== MODO 3: PROCESAMIENTO POR LOTES ====")
        
        logger.info("Iniciando procesamiento por lotes con identificación facial...")
        # Crear detector SIN CSV configurado inicialmente
        detector = PersonCounterROI(model_path="yolov8n.pt", confidence_threshold=0.45,
                                   use_face_recognition=True,
                                   csv_output_path=None)
        roi_points = [(200, 150), (600, 150), (700, 400), (100, 400)]
        detector.set_roi_zone(roi_points)
        
        cap = cv2.VideoCapture(0)
        frame_count = 0
        
        try:
            while frame_count < 300:
                ret, frame = cap.read()
                if not ret:
                    break
                
                results = detector.detect_and_count(frame)
                annotated = draw_visualization(frame, results, detector)
                
                cv2.imshow('Batch Processing - Identificacion Facial', annotated)
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
                
                frame_count += 1
                
                if frame_count % 30 == 0:
                    logger.info(f"Frames: {frame_count}, Total contadas: {detector.person_count_total}, "
                              f"Rostros identificados: {len(detector.face_encodings_db)}")
        
        finally:
            cap.release()
            cv2.destroyAllWindows()
            logger.info(f"Procesamiento completado. Total contado: {detector.person_count_total}")
            
            # Preguntar si guardar en CSV al final
            csv_file = ask_save_csv("detecciones_batch.csv")
            if csv_file and detector.detection_history:
                detector.export_to_csv(csv_file)
    
    elif choice == "4":
        logger.info("Saliendo...")
    else:
        logger.error("Opción inválida")


if __name__ == "__main__":
    main()
