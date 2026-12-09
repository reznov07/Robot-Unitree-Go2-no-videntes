import cv2
import numpy as np

# 1. Cargar la imagen
img = cv2.imread('guia_007_045145_t6.3s.jpg') # Usa la que quieras

# 2. Convertir a escala de grises
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# 3. Inicializar ORB con más puntos para que se vea bien disperso
orb = cv2.ORB_create(nfeatures=1000)

# 4. Detectar puntos clave
keypoints, descriptors = orb.detectAndCompute(gray, None)

# 5. Dibujar SOLO los puntitos (sin los círculos gigantes)
# Cambiamos la bandera a DEFAULT y hacemos los puntos pequeños
img_orb = cv2.drawKeypoints(img, keypoints, None, color=(0, 255, 0), flags=cv2.DrawMatchesFlags_DEFAULT)

# 6. Opcional: Hacer los puntitos más pequeños si aún se ven grandes
# (Si quieres, puedes dibujarlos manualmente con un bucle, pero esto suele bastar)

cv2.imwrite('inspeccion_orb_puntos7.jpg', img_orb)
print("¡Imagen con puntos ORB generada!")