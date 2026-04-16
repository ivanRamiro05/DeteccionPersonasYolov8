"""
Script para convertir modelo YOLOv8 a TensorFlow Lite (TFLite)
Optimizado para usar en dispositivos móviles Android
"""

import os
import logging
from pathlib import Path
from ultralytics import YOLO

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class YOLOConverter:
    """Convierte modelos YOLO a formatos móviles"""
    
    @staticmethod
    def convert_to_tflite(model_path: str = "yolov8n.pt", 
                          output_dir: str = "../models",
                          model_size: str = "nano") -> str:
        """
        Convertir modelo YOLO a TensorFlow Lite
        
        Args:
            model_path: Ruta del modelo YOLO
            output_dir: Directorio de salida
            model_size: Tamaño del modelo (nano, small, medium, large, xlarge)
            
        Returns:
            Ruta del modelo convertido
        """
        logger.info(f"Iniciando conversión de {model_path} a TFLite...")
        
        # Crear directorio de salida
        os.makedirs(output_dir, exist_ok=True)
        
        # Cargar modelo
        model = YOLO(model_path)
        
        # Exportar a TFLite
        output_path = model.export(format='tflite', imgsz=320)
        logger.info(f"Modelo convertido: {output_path}")
        
        return output_path
    
    @staticmethod
    def get_best_mobile_model(model_size: str = "nano") -> str:
        """
        Obtener la mejor configuración para dispositivos móviles
        
        Args:
            model_size: nano, small, medium, large
            
        Returns:
            Nombre del archivo de modelo
        """
        models = {
            "nano": "yolov8n.pt",      # Más ligero, más rápido
            "small": "yolov8s.pt",     # Balance
            "medium": "yolov8m.pt",    # Mejor precisión
            "large": "yolov8l.pt",     # Máxima precisión
        }
        
        return models.get(model_size, "yolov8n.pt")
    
    @staticmethod
    def convert_onnx(model_path: str = "yolov8n.pt", 
                     output_dir: str = "../models") -> str:
        """
        Convertir a ONNX (formato compatible con muchas plataformas)
        
        Args:
            model_path: Ruta del modelo YOLO
            output_dir: Directorio de salida
            
        Returns:
            Ruta del modelo ONNX
        """
        logger.info(f"Convertiendo {model_path} a ONNX...")
        
        os.makedirs(output_dir, exist_ok=True)
        
        model = YOLO(model_path)
        output_path = model.export(format='onnx', imgsz=320)
        logger.info(f"Modelo ONNX: {output_path}")
        
        return output_path
    
    @staticmethod
    def quantize_model(model_path: str, 
                      output_dir: str = "../models",
                      quantization_type: str = "int8") -> str:
        """
        Aplicar cuantización al modelo para reducir tamaño y memoria
        
        Args:
            model_path: Ruta del modelo
            output_dir: Directorio de salida
            quantization_type: int8 o float16
            
        Returns:
            Ruta del modelo cuantizado
        """
        logger.info(f"Cuantizando modelo con {quantization_type}...")
        
        os.makedirs(output_dir, exist_ok=True)
        
        model = YOLO(model_path)
        
        # Para TFLite con cuantización
        output_path = model.export(format='tflite', imgsz=320, int8=True)
        logger.info(f"Modelo cuantizado: {output_path}")
        
        return output_path


def main():
    """Ejemplo de conversión de modelos"""
    
    # Crear instancia del convertidor
    converter = YOLOConverter()
    
    # Obtener mejor modelo para móvil (nano es el más ligero)
    best_model = converter.get_best_mobile_model(model_size="nano")
    logger.info(f"Modelo seleccionado para móvil: {best_model}")
    
    # Convertir a TFLite
    logger.info("\n=== Convirtiendo a TensorFlow Lite ===")
    tflite_path = converter.convert_to_tflite(
        model_path=best_model,
        output_dir="../models"
    )
    
    # Convertir a ONNX
    logger.info("\n=== Convirtiendo a ONNX ===")
    onnx_path = converter.convert_onnx(
        model_path=best_model,
        output_dir="../models"
    )
    
    # Cuantizar para dispositivos móviles
    logger.info("\n=== Cuantizando modelo ===")
    quantized_path = converter.quantize_model(
        model_path=best_model,
        output_dir="../models"
    )
    
    logger.info("\n=== Conversión completada ===")
    logger.info(f"TFLite: {tflite_path}")
    logger.info(f"ONNX: {onnx_path}")
    logger.info(f"Cuantizado: {quantized_path}")


if __name__ == "__main__":
    main()
