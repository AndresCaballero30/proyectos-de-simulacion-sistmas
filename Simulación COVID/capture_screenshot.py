import time
import subprocess
import os
from PIL import ImageGrab

def capture():
    print("Iniciando la aplicación para tomar captura de pantalla...")
    # Ejecutar main.py en un subproceso
    proc = subprocess.Popen(["python", "main.py"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    
    # Esperar 4 segundos para que se cargue la interfaz gráfica completa
    time.sleep(4.0)
    
    print("Tomando captura de pantalla...")
    # Crear carpeta para imágenes si no existe
    os.makedirs("assets", exist_ok=True)
    
    # Capturar la pantalla
    screenshot = ImageGrab.grab()
    screenshot_path = os.path.join("assets", "screenshot.png")
    screenshot.save(screenshot_path)
    print(f"Captura de pantalla guardada en: {screenshot_path}")
    
    # Finalizar el proceso de la aplicación
    proc.terminate()
    try:
        proc.wait(timeout=2)
    except subprocess.TimeoutExpired:
        proc.kill()
    print("Aplicación cerrada exitosamente.")

if __name__ == "__main__":
    capture()
