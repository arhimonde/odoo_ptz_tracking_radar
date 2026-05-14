import cv2
import threading
import time

class IPCamera:
    """
    Clasă pentru captură video RTSP cu latență zero.
    Folosește un thread separat pentru a consuma buffer-ul OpenCV în timp real.
    """
    def __init__(self, rtsp_url):
        self.rtsp_url = rtsp_url
        self.cap = cv2.VideoCapture(self.rtsp_url)
        
        if not self.cap.isOpened():
            raise ValueError(f"Nu s-a putut deschide fluxul RTSP la: {self.rtsp_url}")
            
        self.frame = None
        self.running = True
        
        # Pornim thread-ul de fundal pentru citire constantă
        self.thread = threading.Thread(target=self._update_frame, daemon=True)
        self.thread.start()
        
        # Așteptăm primul cadru
        while self.frame is None:
            time.sleep(0.1)
        
        print(f"Flux video inițializat cu succes: {self.rtsp_url}")

    def _update_frame(self):
        """
        Metodă privată care rulează în thread separat.
        Consumă buffer-ul și păstrează doar ultimul cadru primit.
        """
        while self.running:
            ret, frame = self.cap.read()
            if ret:
                self.frame = frame
            else:
                print("Avertisment: S-a pierdut conexiunea cu camera. Reîncercare...")
                self.cap.open(self.rtsp_url)
                time.sleep(2)

    def get_frame(self):
        """
        Returnează cel mai recent cadru capturat (Zero Latency).
        """
        return self.frame

    def release(self):
        """
        Oprește thread-ul și eliberează resursele camerei.
        """
        self.running = False
        if self.thread.is_alive():
            self.thread.join()
        self.cap.release()
        print("Resursele camerei au fost eliberate.")

if __name__ == "__main__":
    # Test rapid (înlocuiește cu URL-ul tău RTSP pentru testare)
    # camera = IPCamera("rtsp://admin:parola@192.168.1.100:554/stream1")
    pass
