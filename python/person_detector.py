"""
Sistema de Detección y Conteo de Personas con YOLOv8 + Reconocimiento Facial
Detecta personas en tiempo real, identifica rostros y las cuenta una sola vez
"""

import cv2
import numpy as np
from ultralytics import YOLO
from collections import defaultdict
from pathlib import Path
import logging
from scipy.spatial.distance import cdist
import csv
from datetime import datetime

# Configurar logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

try:
    import face_recognition
    FACE_RECOGNITION_AVAILABLE = True
except ImportError:
    FACE_RECOGNITION_AVAILABLE = False
    logger.warning("face_recognition no instalado. Usando detección de rostros con OpenCV.")


class PersonCounterROI:
    """Detector y contador de personas con identificación facial"""
    
    def __init__(self, model_path: str = "yolov8n.pt", confidence_threshold: float = 0.5, 
                 use_face_recognition: bool = True, csv_output_path: str = None):
        """
        Inicializar el detector de personas con reconocimiento facial
        
        Args:
            model_path: Ruta del modelo YOLO
            confidence_threshold: Confianza mínima para detecciones
            use_face_recognition: Usar face_recognition si está disponible
            csv_output_path: Ruta para guardar CSV con datos de personas detectadas
        """
        self.model = YOLO(model_path)
        self.confidence_threshold = confidence_threshold
        self.person_class_id = 0  # En COCO, la clase 0 es 'persona'
        self.track_history = defaultdict(lambda: [])
        self.person_count_total = 0
        self.person_roi_state = {}  # {person_id: 'inside' o 'outside'}
        
        # Sistema de identificación facial
        self.use_face_recognition = use_face_recognition and FACE_RECOGNITION_AVAILABLE
        self.face_encodings_db = {}  # {face_id: encoding}
        self.face_id_counter = 0
        self.face_similarity_threshold = 0.6  # Umbral de similitud (0-1)
        
        # Cascade para detección de rostros (respaldo si face_recognition no está disponible)
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        
        # Mapping: person_id → face_id
        self.person_to_face_id = {}
        
        # Personas ya contadas (no se repetirán)
        self.counted_persons = set()
        
        # Sistema de guardado en CSV
        self.csv_output_path = csv_output_path
        self.detection_history = []  # Guardar en memoria para exportar después
        self._initialize_csv()
        
        logger.info(f"Modelo cargado: {model_path}")
        logger.info(f"Umbral de confianza: {confidence_threshold}")
        if self.use_face_recognition:
            logger.info("Reconocimiento facial: HABILITADO (face_recognition)")
        else:
            logger.info("Reconocimiento facial: OpenCV Cascade Classifier")
        if self.csv_output_path:
            logger.info(f"Archivo CSV de guardado: {self.csv_output_path}")
    
    def _initialize_csv(self):
        """
        Inicializar el archivo CSV para guardar datos de personas detectadas
        """
        if self.csv_output_path is None:
            return
        
        try:
            # Crear archivo CSV con encabezados si no existe
            file_exists = Path(self.csv_output_path).exists()
            with open(self.csv_output_path, 'a', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=['numero_persona', 'timestamp', 'fecha_hora', 'face_id', 'confidence'])
                if not file_exists:
                    writer.writeheader()
                    logger.info(f"Archivo CSV creado: {self.csv_output_path}")
        except Exception as e:
            logger.error(f"Error al inicializar CSV: {e}")
    
    def _save_person_to_csv(self, person_number: int, face_id: int, confidence: float = 0.0):
        """
        Guardar información de persona detectada en CSV (en memoria y archivo si está configurado)
        
        Args:
            person_number: Número secuencial de persona
            face_id: ID del rostro detectado (o None)
            confidence: Confianza de la detección
        """
        now = datetime.now()
        timestamp = now.timestamp()  # Timestamp UNIX
        fecha_hora = now.strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]  # Hasta milisegundos
        
        # Guardar en memoria SIEMPRE
        record = {
            'numero_persona': person_number,
            'timestamp': f"{timestamp:.3f}",
            'fecha_hora': fecha_hora,
            'face_id': face_id if face_id is not None else 'N/A',
            'confidence': f"{confidence*100:.1f}%"
        }
        self.detection_history.append(record)
        logger.info(f"✓ Detección registrada: Persona #{person_number} a {fecha_hora}")
        
        # Guardar en archivo si está configurado
        if self.csv_output_path is None:
            return
        
        try:
            with open(self.csv_output_path, 'a', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=['numero_persona', 'timestamp', 'fecha_hora', 'face_id', 'confidence'])
                writer.writerow(record)
                logger.info(f"✓ Registro guardado en CSV: {self.csv_output_path}")
        except Exception as e:
            logger.error(f"Error al guardar en CSV: {e}")
    
    def export_to_csv(self, filepath: str):
        """
        Exportar historial de detecciones a un archivo CSV
        
        Args:
            filepath: Ruta del archivo donde guardar
        """
        if len(self.detection_history) == 0:
            logger.warning("No hay detecciones para guardar")
            return False
        
        try:
            with open(filepath, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=['numero_persona', 'timestamp', 'fecha_hora', 'face_id', 'confidence'])
                writer.writeheader()
                writer.writerows(self.detection_history)
            logger.info(f"✅ {len(self.detection_history)} detecciones guardadas en: {filepath}")
            return True
        except Exception as e:
            logger.error(f"Error al exportar CSV: {e}")
            return False
    
    def set_roi_zone(self, roi_points: list):
        """
        Establecer la zona de interés (ROI) como polígono
        
        Args:
            roi_points: Lista de puntos (x, y) que forman el polígono
                       Ejemplo: [(100, 200), (300, 200), (350, 400), (50, 400)]
        """
        self.roi_points = np.array(roi_points, dtype=np.int32)
        logger.info(f"ROI establecida con {len(roi_points)} puntos")
    
    def _extract_face_encoding(self, frame: np.ndarray, bbox: list) -> np.ndarray:
        """
        Extraer encoding del rostro dentro de un bounding box
        
        Args:
            frame: Frame de video
            bbox: Bounding box [x1, y1, x2, y2]
            
        Returns:
            Encoding del rostro o None
        """
        x1, y1, x2, y2 = bbox
        
        # Expandir región para captar mejor el rostro
        h, w = frame.shape[:2]
        expand = int((x2 - x1) * 0.1)
        x1 = max(0, x1 - expand)
        y1 = max(0, y1 - expand)
        x2 = min(w, x2 + expand)
        y2 = min(h, y2 + expand)
        
        face_roi = frame[y1:y2, x1:x2]
        
        if face_roi.size == 0:
            return None
        
        try:
            if self.use_face_recognition:
                # Obtener encoding con face_recognition
                face_encodings = face_recognition.face_encodings(face_roi)
                if len(face_encodings) > 0:
                    return face_encodings[0]
            else:
                # Usar cascade classifier como respaldo
                rgb_roi = cv2.cvtColor(face_roi, cv2.COLOR_BGR2RGB)
                faces = self.face_cascade.detectMultiScale(rgb_roi, 1.1, 4)
                if len(faces) > 0:
                    # Crear un vector característico simple basado en el área detectada
                    return np.mean(rgb_roi, axis=(0, 1)).astype(np.float32)
        except Exception as e:
            logger.debug(f"Error al extraer rostro: {e}")
        
        return None
    
    def _find_matching_face(self, encoding: np.ndarray) -> int:
        """
        Buscar si una codificación de rostro ya existe en la base de datos
        
        Args:
            encoding: Encoding del rostro actual
            
        Returns:
            face_id si encuentra coincidencia, -1 si no
        """
        if len(self.face_encodings_db) == 0:
            return -1
        
        # Comparar con todos los rostros almacenados
        min_distance = float('inf')
        best_match_id = -1
        
        for face_id, stored_encoding in self.face_encodings_db.items():
            if self.use_face_recognition:
                # Distancia euclidiana entre encodings
                distance = np.linalg.norm(encoding - stored_encoding)
            else:
                # Similitud de características simples
                distance = np.linalg.norm(encoding - stored_encoding)
            
            if distance < min_distance:
                min_distance = distance
                best_match_id = face_id
        
        # Si la distancia es menor al umbral, es la misma persona
        if min_distance < (0.4 if self.use_face_recognition else 50):
            return best_match_id
        
        return -1
    
    def _register_face(self, encoding: np.ndarray) -> int:
        """
        Registrar un nuevo rostro en la base de datos
        
        Args:
            encoding: Encoding del rostro
            
        Returns:
            ID del rostro registrado
        """
        face_id = self.face_id_counter
        self.face_encodings_db[face_id] = encoding
        self.face_id_counter += 1
        return face_id
    
    def _get_face_id_for_detection(self, frame: np.ndarray, bbox: list) -> int:
        """
        Obtener o crear ID de rostro para una detección
        
        Args:
            frame: Frame de video
            bbox: Bounding box de la person
            
        Returns:
            ID del rostro / área detectada
        """
        encoding = self._extract_face_encoding(frame, bbox)
        
        if encoding is None:
            # Si no se detectó rostro, usar ID basado en posición
            return None
        
        # Buscar si este rostro ya existe
        matching_face_id = self._find_matching_face(encoding)
        
        if matching_face_id != -1:
            return matching_face_id
        
        # Registrar nuevo rostro
        new_face_id = self._register_face(encoding)
        logger.debug(f"Nuevo rostro registrado: ID={new_face_id}")
        return new_face_id
    
    def _is_point_in_roi(self, point: tuple) -> bool:
        """
        Verificar si un punto está dentro de la ROI usando algoritmo de rayos
        
        Args:
            point: Coordenadas (x, y) del punto
            
        Returns:
            True si el punto está dentro de la ROI
        """
        if not hasattr(self, 'roi_points'):
            return True
        
        return cv2.pointPolygonTest(self.roi_points, point, False) >= 0

    
    def _get_center_point(self, bbox: list) -> tuple:
        """
        Obtener el punto central de un bounding box
        
        Args:
            bbox: Lista [x1, y1, x2, y2]
            
        Returns:
            Tupla (center_x, center_y)
        """
        x1, y1, x2, y2 = bbox
        center_x = (x1 + x2) / 2
        center_y = (y1 + y2) / 2
        return (int(center_x), int(center_y))
    
    def detect_and_count(self, frame: np.ndarray) -> dict:
        """
        Detectar personas, identificar rostros y contar una sola vez por persona
        
        Args:
            frame: Frame de video
            
        Returns:
            Diccionario con información de detecciones y conteos
        """
        results = self.model(frame, conf=self.confidence_threshold, verbose=False, tracker="botsort.yaml")
        
        detections_in_roi = []
        detections_outside_roi = []
        people_current_frame = {}  # {person_id: state}
        
        # Procesar todas las detecciones
        for r in results:
            if r.boxes is not None:
                for box in r.boxes:
                    cls = int(box.cls)
                    conf = float(box.conf)
                    
                    # Solo personas
                    if cls != self.person_class_id:
                        continue
                    
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    bbox = [x1, y1, x2, y2]
                    center_point = self._get_center_point(bbox)
                    
                    # ID: usar tracking si existe, sino usar detección facial
                    if box.id is not None:
                        track_id = int(box.id)
                    else:
                        track_id = f"no_id_{center_point[0]//10}_{center_point[1]//10}"
                    
                    # Obtener ID de rostro para mejor identificación
                    face_id = self._get_face_id_for_detection(frame, bbox)
                    
                    # Crear ID único combinando track_id y face_id
                    if face_id is not None:
                        unique_id = f"face_{face_id}"
                    else:
                        unique_id = f"track_{track_id}"
                    
                    # Verificar si está en la ROI
                    in_roi = self._is_point_in_roi(center_point)
                    
                    if in_roi:
                        detections_in_roi.append({
                            'bbox': bbox,
                            'center': center_point,
                            'confidence': conf,
                            'track_id': track_id,
                            'face_id': face_id,
                            'unique_id': unique_id
                        })
                        people_current_frame[unique_id] = 'inside'
                    else:
                        detections_outside_roi.append({
                            'bbox': bbox,
                            'center': center_point,
                            'confidence': conf,
                            'track_id': track_id,
                            'face_id': face_id,
                            'unique_id': unique_id
                        })
                        people_current_frame[unique_id] = 'outside'
        
        # Detectar transiciones: outside → inside (SUMA +1)
        for detection in detections_in_roi:
            person_id = detection['unique_id']
            previous_state = self.person_roi_state.get(person_id, 'outside')
            
            # Transición: estaba fuera, ahora está dentro
            if previous_state == 'outside' and person_id not in self.counted_persons:
                self.person_count_total += 1
                self.counted_persons.add(person_id)
                face_id = detection.get('face_id')
                confidence = detection.get('confidence', 0.0)
                logger.info(f"✓ Nueva persona contada: {person_id} (Total: {self.person_count_total})")
                
                # Guardar en CSV
                self._save_person_to_csv(self.person_count_total, face_id, confidence)
        
        # Actualizar estados
        self.person_roi_state = people_current_frame
        
        return {
            'detections': detections_in_roi,
            'count_in_roi': len(detections_in_roi),
            'total_counted': self.person_count_total,
            'frame': frame
        }

    
    def draw_detections(self, frame: np.ndarray, detections_data: dict, 
                       draw_roi: bool = True, draw_boxes: bool = True) -> np.ndarray:
        """
        Dibujar detecciones con información de rostros y ROI
        
        Args:
            frame: Frame original
            detections_data: Datos de detecciones
            draw_roi: Dibujar la región de interés
            draw_boxes: Dibujar bounding boxes
            
        Returns:
            Frame con anotaciones
        """
        output_frame = frame.copy()
        
        # Dibujar ROI
        if draw_roi and hasattr(self, 'roi_points'):
            roi_overlay = output_frame.copy()
            cv2.fillPoly(roi_overlay, [self.roi_points], (0, 255, 0))
            cv2.addWeighted(roi_overlay, 0.15, output_frame, 0.85, 0, output_frame)
            cv2.polylines(output_frame, [self.roi_points], True, (0, 255, 0), 3)
            cv2.putText(output_frame, "ZONA DE CONTEO", (self.roi_points[0][0] + 5, 
                       self.roi_points[0][1] - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3)
        
        # Dibujar detecciones
        if draw_boxes:
            for detect in detections_data['detections']:
                x1, y1, x2, y2 = detect['bbox']
                center = detect['center']
                conf = detect['confidence']
                unique_id = detect.get('unique_id', 'unknown')
                face_id = detect.get('face_id')
                
                # Color: verde si tiene rostro detectado, cyan si no
                color = (0, 255, 0) if face_id is not None else (255, 255, 0)
                
                # Bounding box más grueso
                cv2.rectangle(output_frame, (x1, y1), (x2, y2), color, 2)
                
                # Círculo en el centro
                cv2.circle(output_frame, center, 8, color, -1)
                cv2.circle(output_frame, center, 10, color, 2)
                
                # Etiqueta con información
                label_text = f"ID:{unique_id} ({conf*100:.0f}%)"
                if face_id is not None:
                    label_text += f" [Face:{face_id}]"
                
                font = cv2.FONT_HERSHEY_SIMPLEX
                font_scale = 0.6
                thickness = 1
                
                (text_width, text_height), baseline = cv2.getTextSize(label_text, font, font_scale, thickness)
                cv2.rectangle(output_frame, (x1, y1-30), (x1 + text_width + 5, y1), color, -1)
                cv2.putText(output_frame, label_text, (x1 + 2, y1 - 10), 
                           font, font_scale, (255, 255, 255), thickness)
        
        # Panel de información
        h, w = output_frame.shape[:2]
        panel_height = 140
        cv2.rectangle(output_frame, (0, 0), (w, panel_height), (0, 0, 0), -1)
        cv2.rectangle(output_frame, (0, 0), (w, panel_height), (255, 255, 255), 2)
        
        # Texto del panel
        y_offset = 25
        cv2.putText(output_frame, "CONTADOR CON IDENTIFICACION FACIAL", (10, y_offset), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
        
        y_offset += 35
        cv2.putText(output_frame, f"En zona: {detections_data['count_in_roi']}", (10, y_offset), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 2)
        
        y_offset += 35
        cv2.putText(output_frame, f"Total contadas: {detections_data['total_counted']}", (10, y_offset), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 255), 2)
        
        y_offset += 35
        cv2.putText(output_frame, f"Rostros en BD: {len(self.face_encodings_db)}", (10, y_offset), 
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (100, 200, 255), 2)
        
        # Panel inferior con instrucciones
        cv2.rectangle(output_frame, (0, h-40), (w, h), (50, 50, 50), -1)
        cv2.putText(output_frame, "Verde=Rostro detectado | Amarillo=Sin rostro | Presiona 'q' para salir", 
                   (10, h-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 1)
        
        return output_frame
    
    def process_video(self, video_path: str, output_path: str = None, 
                     roi_points: list = None, display: bool = True):
        """
        Procesar un video y contar personas
        
        Args:
            video_path: Ruta del video o 0 para webcam
            output_path: Ruta para guardar el video procesado
            roi_points: Puntos de la ROI
            display: Mostrar el video en tiempo real
        """
        cap = cv2.VideoCapture(video_path if isinstance(video_path, str) else int(video_path))
        
        if not cap.isOpened():
            logger.error(f"No se pudo abrir: {video_path}")
            return
        
        # Configurar ROI
        if roi_points:
            self.set_roi_zone(roi_points)
        
        # Configurar escritor de video
        writer = None
        if output_path:
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            fps = cap.get(cv2.CAP_PROP_FPS)
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        
        frame_count = 0
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Procesar frame
                results = self.detect_and_count(frame)
                annotated_frame = self.draw_detections(frame, results)
                
                # Guardar frame
                if writer:
                    writer.write(annotated_frame)
                
                # Mostrar
                if display:
                    cv2.imshow('Person Counter', annotated_frame)
                    if cv2.waitKey(1) & 0xFF == ord('q'):
                        break
                
                frame_count += 1
                if frame_count % 30 == 0:
                    logger.info(f"Frames procesados: {frame_count}, Total contados: {self.person_count_total}")
        
        finally:
            cap.release()
            if writer:
                writer.release()
            cv2.destroyAllWindows()
            logger.info(f"Video procesado. Total de personas contadas: {self.person_count_total}")


def main():
    """Ejemplo de uso del detector"""
    # Crear detector (yolov8n es el modelo más ligero y rápido)
    detector = PersonCounterROI(model_path="yolov8n.pt", confidence_threshold=0.5)
    
    # Definir ROI (modificar según necesidad)
    roi_points = [
        (200, 150),
        (600, 150),
        (700, 400),
        (100, 400)
    ]
    
    # Procesar video de ejemplo
    # detector.process_video(0, roi_points=roi_points, display=True)  # Webcam
    
    # O procesar un archivo de video
    # detector.process_video("video.mp4", output_path="output.mp4", 
    #                        roi_points=roi_points, display=True)
    
    logger.info("Detector inicializado correctamente")


if __name__ == "__main__":
    main()
