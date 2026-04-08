import os
from PIL import Image
from rembg import remove
import io

# ================= LÓGICA DE PROCESAMIENTO =================
def Procesar_Imagen_Personalizada(session_ia, ruta_entrada, carpeta_salida, bg_color=None):
    """
    bg_color: tuple (R, G, B, A) o None para transparente
    """
    try:
        if session_ia is None:
            return False, "Sesión IA no inicializada."

        nombre_archivo = os.path.basename(ruta_entrada)
        nombre_sin_ext = os.path.splitext(nombre_archivo)[0]
        
        # Si hay color, usamos .jpg; si es transparente, usamos .png
        extension = ".jpg" if bg_color else ".png"
        ruta_salida = os.path.join(carpeta_salida, f"{nombre_sin_ext}{extension}")

        # --- LÓGICA DE PROCESAMIENTO ---
        with open(ruta_entrada, "rb") as i:
            input_data = i.read()
            
            # Procesar con rembg
            # Si bg_color es None, remove() devuelve transparencia
            output_data = remove(input_data, session=session_ia, bgcolor=bg_color)
            
            img = Image.open(io.BytesIO(output_data))
            
            if bg_color:
                # Si hay fondo, convertimos a RGB para guardar como JPEG
                img = img.convert("RGB")
                img.save(ruta_salida, "JPEG", quality=95)
            else:
                # Si es transparente, guardamos como PNG
                img.save(ruta_salida, "PNG")

        return True, f"Guardado en {extension}"

    except Exception as e:
        return False, str(e)