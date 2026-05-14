import cv2
import time
from video_stream import IPCamera
from target_tracker import PerimeterTracker
from motion_brain import PTZControllerMath
from camera_motors import PTZDriver

# Configurări Cameră
RTSP_URL = "rtsp://admin:parola@192.168.1.100:554/stream1"
CAM_IP = "192.168.1.100"
CAM_PORT = 80
CAM_USER = "admin"
CAM_PASS = "parola"

# Moduri de funcționare
PATROL_MODE = "PATROL"
TRACKING_MODE = "TRACKING"

def main():
    print("--- Pornire Sistem Autonomous PTZ Tracking Radar ---")
    
    # 1. Inițializare Componente
    try:
        camera = IPCamera(RTSP_URL)
        tracker = PerimeterTracker(model_path="yolov8n.engine") # Folosim .engine pe Jetson
        brain = PTZControllerMath(width=1920, height=1080)
        motors = PTZDriver(CAM_IP, CAM_PORT, CAM_USER, CAM_PASS)
    except Exception as e:
        print(f"Eroare critică la inițializare: {e}")
        return

    current_mode = PATROL_MODE
    last_target_time = time.time()
    
    print(f"Sistem activ. Mod curent: {current_mode}")

    try:
        while True:
            # Obținem cel mai recent cadru (Zero Latency)
            frame = camera.get_frame()
            if frame is None:
                continue

            # Rulăm tracking-ul AI
            target = tracker.get_primary_target(frame)

            if current_mode == PATROL_MODE:
                # În modul PATROL: Rotire lentă spre dreapta
                motors.send_velocity_command(pan_speed=0.1, tilt_speed=0.0)
                
                if target is not None:
                    print("!!! TINTA DETECTATA !!! Comutare în modul TRACKING.")
                    current_mode = TRACKING_MODE
                    brain.reset() # Curățăm memoria PID pentru noua țintă

            elif current_mode == TRACKING_MODE:
                if target is not None:
                    track_id, (cx, cy) = target
                    last_target_time = time.time()
                    
                    # Calculăm vitezele PID pentru a centra ținta
                    pan_v, tilt_v = brain.calculate_velocities(cx, cy)
                    
                    # Trimitem comenzile la motoare
                    motors.send_velocity_command(pan_v, tilt_v)
                    
                    # Vizualizare (opțional, pentru debug pe Jetson)
                    cv2.circle(frame, (cx, cy), 10, (0, 0, 255), -1)
                    cv2.putText(frame, f"TRACKING ID: {track_id}", (cx+15, cy), 
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
                else:
                    # Am pierdut ținta. Verificăm dacă au trecut 5 secunde
                    elapsed_lost = time.time() - last_target_time
                    
                    if elapsed_lost > 5.0:
                        print("Tinta pierdută pentru mai mult de 5 secunde. Revenire la PATROL.")
                        motors.stop_motors()
                        current_mode = PATROL_MODE
                    else:
                        # Oprire temporară în timp ce căutăm ținta pierdută
                        motors.stop_motors()

            # Afișare status pe ecran
            cv2.putText(frame, f"MODE: {current_mode}", (50, 50), 
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            
            # Afișare stream (apasă 'q' pentru ieșire)
            cv2.imshow("PTZ Radar Dashboard", frame)
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    except KeyboardInterrupt:
        print("\nOprire manuală detectată.")
    finally:
        # Eliberare resurse
        motors.stop_motors()
        camera.release()
        cv2.destroyAllWindows()
        print("Sistem închis corect.")

if __name__ == "__main__":
    main()
