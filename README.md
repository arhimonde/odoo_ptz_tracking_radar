# Radar de Seguimiento PTZ Autónomo

Este proyecto implementa un sistema de seguridad inteligente que transforma una cámara IP PTZ convencional en un radar de seguimiento autónomo. Utiliza Inteligencia Artificial para detectar objetivos (personas o vehículos) y algoritmos de control avanzado para seguirlos físicamente en tiempo real.

Está optimizado específicamente para la **NVIDIA Jetson Orin Nano**, aprovechando los núcleos CUDA mediante TensorRT.

## 🚀 Características Principales
- **Detección con IA**: Implementación de YOLOv8 optimizada para identificar objetivos con alta precisión.
- **Seguimiento con DeepSORT**: Mantiene la identidad del objetivo incluso si se oculta temporalmente tras obstáculos.
- **Control de Movimiento PID**: Utiliza lógica Proporcional-Integral-Derivativa para asegurar movimientos de cámara suaves, eliminando sacudidas.
- **Protocolo ONVIF**: Compatibilidad universal con cámaras IP industriales (Hikvision, Dahua, Axis, etc.).
- **Latencia Cero**: Sistema de ingestión de video mediante hilos (multithreading) que elimina el retraso del buffer RTSP.

## 🛠️ Modos de Operación
1. **MODO PATRULLA**: La cámara realiza un escaneo horizontal constante del perímetro buscando amenazas.
2. **MODO SEGUIMIENTO**: Una vez detectado un objetivo, el sistema "bloquea" la cámara sobre él y lo mantiene centrado en el campo visual.

## 📋 Requisitos
- Hardware: NVIDIA Jetson Orin Nano (recomendado) o PC con GPU NVIDIA.
- Software: Python 3.10+, TensorRT.
- Cámara: Cualquier cámara IP con soporte RTSP y ONVIF.

## 🔧 Instalación
1. Clonar el repositorio:
   ```bash
   git clone https://github.com/arhimonde/odoo_ptz_tracking_radar.git
   cd odoo_ptz_tracking_radar
   ```
2. Instalar dependencias:
   ```bash
   pip install -r requirements.txt
   ```

## 🚦 Uso
Configura las credenciales de tu cámara (IP, usuario, contraseña) en el archivo `main.py` y ejecuta:
```bash
python3 main.py
```

---
*Desarrollado para la integración avanzada con sistemas Odoo y seguridad perimetral automatizada.*
