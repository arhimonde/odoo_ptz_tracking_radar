from onvif import ONVIFCamera

class PTZDriver:
    def __init__(self, ip, port, user, password):
        """
        Inițializează conexiunea ONVIF cu camera PTZ.
        """
        self.ip = ip
        self.port = port
        self.user = user
        self.password = password
        
        # Conectare la cameră
        # WSDL path: De obicei biblioteca are fișierele WSDL incluse
        self.cam = ONVIFCamera(ip, port, user, password)
        
        # Creăm serviciile necesare
        self.ptz = self.cam.create_ptz_service()
        self.media = self.cam.create_media_service()
        
        # Extragem profilul media principal și token-ul PTZ
        self.profile = self.media.GetProfiles()[0]
        self.token = self.profile.token
        
        print(f"Conectat cu succes la camera {self.ip}. Profile Token: {self.token}")

    def send_velocity_command(self, pan_speed, tilt_speed, zoom_speed=0.0):
        """
        Trimite o comandă de mișcare continuă (ContinuousMove).
        Vitezele trebuie să fie între -1.0 și 1.0.
        """
        # Creăm structura cererii ContinuousMove
        request = self.ptz.create_type('ContinuousMove')
        request.ProfileToken = self.token
        
        # Configurăm vitezele de Pan, Tilt și Zoom
        # x: Pan, y: Tilt
        request.Velocity = {
            'PanTilt': {
                'x': pan_speed,
                'y': tilt_speed
            },
            'Zoom': {
                'x': zoom_speed
            }
        }
        
        # Executăm mișcarea
        try:
            self.ptz.ContinuousMove(request)
        except Exception as e:
            print(f"Eroare la trimiterea comenzii PTZ: {e}")

    def stop_motors(self):
        """
        Oprește orice mișcare a motoarelor Pan, Tilt și Zoom.
        """
        try:
            self.ptz.Stop({'ProfileToken': self.token, 'PanTilt': True, 'Zoom': True})
            # print("Motoare oprite.")
        except Exception as e:
            print(f"Eroare la oprirea motoarelor: {e}")

if __name__ == "__main__":
    # Test (necesită cameră reală)
    # driver = PTZDriver('192.168.1.100', 80, 'admin', 'parola')
    # driver.send_velocity_command(0.1, 0.0)
    pass
