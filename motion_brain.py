from simple_pid import PID

class PTZControllerMath:
    def __init__(self, width=1920, height=1080):
        """
        Inițializează controlerele PID pentru Pan și Tilt.
        width/height: Rezoluția camerei pentru a stabili setpoint-ul la centru.
        """
        self.width = width
        self.height = height
        
        # Setpoint-ul este centrul imaginii
        self.setpoint_x = width // 2
        self.setpoint_y = height // 2
        
        # Coeficienți PID (pot fi ajustați în funcție de viteza de răspuns a camerei tale)
        # Kp: Proporțional (viteza de reacție)
        # Ki: Integral (corecție erori cumulative)
        # Kd: Derivativ (amortizare pentru a preveni overshoot-ul)
        kp, ki, kd = 0.0015, 0.0001, 0.0001
        
        # PID pentru Pan (Axa X)
        self.pid_pan = PID(kp, ki, kd, setpoint=self.setpoint_x)
        self.pid_pan.output_limits = (-1.0, 1.0) # Scalare ONVIF
        
        # PID pentru Tilt (Axa Y)
        # Notă: Inversăm semnul dacă mișcarea Tilt este inversă în camera ta
        self.pid_tilt = PID(kp, ki, kd, setpoint=self.setpoint_y)
        self.pid_tilt.output_limits = (-1.0, 1.0) # Scalare ONVIF

    def calculate_velocities(self, target_x, target_y):
        """
        Calculează vitezele necesare pentru a centra ținta.
        target_x, target_y: Coordonatele centrului obiectului detectat.
        Returnează: (pan_velocity, tilt_velocity) în format ONVIF [-1.0, 1.0]
        """
        # Calculăm ieșirea PID
        # Dacă target_x > setpoint_x, eroarea (setpoint - input) este negativă.
        # Pentru a centra, camera trebuie să se miște spre dreapta (pozitiv).
        # Prin urmare, inversăm semnul ieșirii PID.
        
        raw_pan = self.pid_pan(target_x)
        raw_tilt = self.pid_tilt(target_y)
        
        # Inversăm ieșirea pentru a "urmări" ținta
        pan_velocity = -float(raw_pan)
        tilt_velocity = float(raw_tilt) # Tilt-ul depinde de orientarea senzorului
        
        return pan_velocity, tilt_velocity

    def reset(self):
        """Resetează starea internă a PID-ului (util când se schimbă ținta)."""
        self.pid_pan.reset()
        self.pid_tilt.reset()

if __name__ == "__main__":
    # Testare logică
    brain = PTZControllerMath(1920, 1080)
    v_p, v_t = brain.calculate_velocities(1000, 600)
    print(f"Viteze calculate: Pan={v_p:.4f}, Tilt={v_t:.4f}")
