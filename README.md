# 🤖 Guía Auditiva Autónoma con Unitree Go2 (ROS 2 Foxy)

Este repositorio contiene la implementación del sistema de navegación y guía auditiva para personas no videntes, desarrollado sobre el robot cuadrúpedo **Unitree Go2**, utilizando **ROS 2 Foxy** en Ubuntu 20.04.

El proyecto integra mapeo 3D (SLAM), navegación autónoma (Nav2) y alertas de audio mediante la API del robot.

## 📋 Tabla de Contenidos
1. [Contexto del Proyecto](#-contexto-del-proyecto)
2. [Requisitos Previos](#-requisitos-previos)
3. [Arquitectura de Software](#-arquitectura-de-software)
4. [Modelo 3D y Validación en RViz](#-modelo-3d-y-validación-en-rviz)
5. [Módulos del Código](#-módulos-del-código)
6. [Cómo Ejecutar el Proyecto](#-cómo-ejecutar-el-proyecto)

---

## 🎯 Contexto del Proyecto
El objetivo es asistir a personas con discapacidad visual en entornos indoor (UTA-DICI). El robot utiliza sus sensores para mapear el entorno, navegar a coordenadas específicas (waypoints) y emitir sonidos guía mediante su altavoz integrado al llegar a los destinos o detectar obstáculos.

## 🛠️ Requisitos Previos
- Ubuntu 20.04 con ROS 2 Foxy.
- SDK del Unitree Go2 (compilado en el workspace `cyclonedds_ws`).
- Dependencias de Nav2 (`nav2_simple_commander`, `nav2_bringup`).
- No se requiere `foxglove_bridge` (se omitió intencionalmente por falta de soporte binario en Foxy).

## 🏗️ Arquitectura de Software
El sistema se comunica mediante **CycloneDDS** y se divide en tres capas principales:
1. **Percepción y Mapeo:** Generación de mapas (`.pgm`/`.yaml`) y detección de obstáculos.
2. **Planificación (Nav2):** Recepción de waypoints y control de trayectoria.
3. **Actuación y Feedback:** Envío de peticiones de audio (`/api/audiohub/request`) y movimiento de motores.

## 🗺️ Modelo 3D y Validación en RViz

### Generación del Modelo 3D (SLAM)
El entorno fue mapeado utilizando los sensores LiDAR y cámaras del Go2. El mapa generado se guardó localmente:
- `/home/unitree/mi_mapa.yaml`
- `/home/unitree/mi_mapa.pgm`

### Visualización y Validación en RViz
La validación del mapa y la localización (AMCL) se realizó en **RViz**. 
*Nota: Debido a la ejecución por SSH sin entorno gráfico en el robot, RViz se ejecuta de forma remota (en la PC host) suscribiéndose a los tópicos de ROS 2 mediante DDS.*

En RViz se verificó:
- La correcta alineación del mapa con la odometría.
- El *TF tree* (Transformaciones) del robot (base_link a map).
- La detección de obstáculos en tiempo real mediante el sensor de visión.

*(Se recomienda agregar una captura de pantalla de RViz aquí mostrando el mapa y el robot)*

## 💻 Módulos del Código (Scripts de Python)

El código implementa la lógica real de navegación y audio, eliminando dependencias innecesarias y resolviendo los conflictos de comunicación del SDK.

### 1. Navegación por Waypoints (`waypoint_navigator.py`)
Utiliza el módulo `nav2_simple_commander` para enviar coordenadas (X, Y, Yaw) al robot. Incluye un algoritmo de monitoreo de progreso y corrección de trayectoria para mitigar la deriva física (ajuste de parámetros del controlador DWB).

### 2. Integración de Audio (`audio_guide_node.py`)
Publica mensajes en el tópico `/api/audiohub/request` utilizando el tipo de mensaje `unitree_api/msg/Request`.
- **API ID 3001:** Sonido de advertencia (obstáculo cercano).
- **API ID 3002:** Sonido de éxito (destino alcanzado).

### 3. Visión Artificial (ORB)
Se integró el algoritmo **ORB (Oriented FAST and Rotated BRIEF)** para la extracción de características y detección de puntos clave. Este módulo se encarga de disparar la alerta de audio (API ID 3001) cuando la cámara detecta un obstáculo a menos de 50 cm.

## 🚀 Cómo Ejecutar el Proyecto

1. **Compilar el workspace:**
```bash
cd /home/unitree/cyclonedds_ws
colcon build --packages-select go2_robot_sdk
source install/setup.bash
