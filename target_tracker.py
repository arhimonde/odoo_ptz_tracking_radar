from ultralytics import YOLO
from deep_sort_realtime.deepsort_tracker import DeepSort
import numpy as np

class PerimeterTracker:
    def __init__(self, model_path="yolov8n.engine"):
        """
        Inițializează detectorul YOLO (TensorRT) și tracker-ul DeepSORT.
        model_path: Calea către fișierul .engine (TensorRT) sau .pt (PyTorch).
        """
        # Încărcăm modelul YOLOv8. Pe Jetson, extensia .engine va folosi TensorRT automat.
        self.model = YOLO(model_path)
        
        # Inițializăm DeepSORT
        # max_age: numărul de cadre în care un obiect poate fi pierdut înainte de a fi șters
        self.tracker = DeepSort(max_age=30, n_init=3)
        
        # Clasele COCO de interes: 0: person, 2: car, 3: motorcycle, 5: bus, 7: truck
        self.target_classes = [0, 2, 3, 5, 7]

    def get_primary_target(self, frame):
        """
        Procesează cadrul, detectează persoanele/vehiculele și returnează ținta principală.
        Returnează: (track_id, (cx, cy)) sau None
        """
        h, w = frame.shape[:2]
        center_frame = (w // 2, h // 2)
        
        # 1. Inferență YOLOv8
        results = self.model(frame, verbose=False, stream=False)[0]
        
        detections = []
        for box in results.boxes:
            cls = int(box.cls[0])
            conf = float(box.conf[0])
            
            if cls in self.target_classes and conf > 0.4:
                # Convertim din [x1, y1, x2, y2] în formatul cerut de DeepSORT: [left, top, w, h]
                xyxy = box.xyxy[0].cpu().numpy()
                left = int(xyxy[0])
                top = int(xyxy[1])
                width = int(xyxy[2] - xyxy[0])
                height = int(xyxy[3] - xyxy[1])
                
                detections.append(([left, top, width, height], conf, str(cls)))

        # 2. Update DeepSORT
        tracks = self.tracker.update_tracks(detections, frame=frame)
        
        primary_target = None
        min_dist_to_center = float('inf')

        for track in tracks:
            if not track.is_confirmed():
                continue
            
            track_id = track.track_id
            ltrb = track.to_ltrb() # [left, top, right, bottom]
            
            # Calculăm centrul bounding box-ului
            cx = int((ltrb[0] + ltrb[2]) / 2)
            cy = int((ltrb[1] + ltrb[3]) / 2)
            
            # Logică de selecție: Cel mai apropiat de centrul imaginii
            dist = np.sqrt((cx - center_frame[0])**2 + (cy - center_frame[1])**2)
            
            if dist < min_dist_to_center:
                min_dist_to_center = dist
                primary_target = (track_id, (cx, cy))

        return primary_target

if __name__ == "__main__":
    # Testarea clasei (necesită un cadru valid)
    # tracker = PerimeterTracker("yolov8n.engine")
    pass
