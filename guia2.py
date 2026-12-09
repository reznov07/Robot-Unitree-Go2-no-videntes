import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from nav2_msgs.action import NavigateToPose
import math
import subprocess
import os

# Configuración de CycloneDDS para la conexión Ethernet
os.environ["LD_LIBRARY_PATH"] = "/home/unitree/cyclonedds_ws/install/cyclonedds/lib:" + os.environ.get("LD_LIBRARY_PATH", "")

class GuiaAuditiva(Node):
    def __init__(self):
        super().__init__('guia_auditiva')
        
        # Conexión con Nav2 (Carga el mapa mi_mapa.yaml)
        self._action_client = ActionClient(self, NavigateToPose, 'navigate_to_pose')
        
        # Ruta predefinida: Eje Y negativo indica desviación a la izquierda
        self.ruta = [
            {'x': 0.0, 'y': 0.0, 'yaw': 0.0},     # Origen
            {'x': 1.2, 'y': -0.2, 'yaw': 0.0},    # Deriva a la izquierda
            {'x': 2.5, 'y': -0.4, 'yaw': 0.0},    # Pasillo
            {'x': 3.8, 'y': -0.5, 'yaw': 0.0}     # Destino
        ]
        self.indice_ruta = 0
        self.en_movimiento = False
        
        # Temporizador para emitir sonidos en bucle cada 1.5s
        self.timer_audio = self.create_timer(1.5, self.emitir_sonido_continuo)

    def emitir_sonido_continuo(self):
        """Emite sonido de guía (API 3001) al AudioHub del robot"""
        if self.en_movimiento:
            # NOTA: Sujeto a restricción parcial por WebRTC
            cmd = "ros2 topic pub --once /webrtc_req go2_interfaces/msg/WebRtcReq \"{api_id: 3001, topic: 'rt/api/audiohub/request', parameter: '{}'}\""
            subprocess.Popen(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    def enviar_siguiente_punto(self):
        """Envía las coordenadas a Nav2"""
        if self.indice_ruta >= len(self.ruta):
            self.en_movimiento = False
            return

        punto = self.ruta[self.indice_ruta]
        goal_msg = NavigateToPose.Goal()
        goal_msg.pose.header.frame_id = 'map'
        goal_msg.pose.pose.position.x = punto['x']
        goal_msg.pose.pose.position.y = punto['y']
        
        # Conversión de yaw a cuaternión
        goal_msg.pose.pose.orientation.z = math.sin(punto['yaw'] / 2.0)
        goal_msg.pose.pose.orientation.w = math.cos(punto['yaw'] / 2.0)

        self.en_movimiento = True 
        self._action_client.wait_for_server()
        self._send_goal_future = self._action_client.send_goal_async(goal_msg)
        self._send_goal_future.add_done_callback(self.goal_response_callback)

    def goal_response_callback(self, future):
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.en_movimiento = False
            return
        self._get_result_future = goal_handle.get_result_async()
        self._get_result_future.add_done_callback(self.get_result_callback)

    def get_result_callback(self, future):
        self.indice_ruta += 1
        self.enviar_siguiente_punto()