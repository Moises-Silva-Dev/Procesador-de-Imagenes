# Procesador de Imágenes con IA 📸

Este es un proyecto desarrollado en Python que utiliza Inteligencia Artificial para **eliminar el fondo** de imágenes o **cambiarlo por un color sólido** de forma automática. Permite trabajar con imágenes individuales o procesar carpetas completas (procesamiento por lotes).

<img width="1085" height="770" alt="Captura de pantalla 2026-04-08 153211" src="https://github.com/user-attachments/assets/f05addb9-8c08-4895-99bb-73313810d5b4" />

## ✨ Características

* **Arrastrar y Soltar (Drag & Drop):** Selecciona archivos o carpetas simplemente arrastrándolos a la interfaz.
* **Procesamiento Masivo:** Ideal para catálogos de productos; procesa cientos de imágenes a la vez.
* **Personalización de Fondo:** Elige entre fondo transparente (PNG) o un color sólido personalizado (JPEG).
* **Vista Previa:** Visualiza la imagen cargada antes de iniciar el proceso.
* **Interfaz Moderna:** Diseño oscuro (Dark Mode) y minimalista usando `CustomTkinter`.

---

## 🛠️ Requisitos e Instalación

Para ejecutar este proyecto, necesitas tener instalado **Python 3.10+**. 

### 1. Clonar o descargar el código
```bash
git clone [https://github.com/tu-usuario/Procesador-Imagenes.git](https://github.com/tu-usuario/Procesador-Imagenes.git)
cd Procesador-Imagenes
```

### 2. Instalar Librerías (Opcional pero recomendado)
```bash
pip install customtkinter Pillow rembg tkinterdnd2
```
Nota: La primera vez que ejecutes el programa, tardará unos segundos extra ya que descargará el modelo de IA automáticamente.

## 🚀 Cómo usar la Aplicación

1. Ejecutar: Abre una terminal en la carpeta del proyecto y ejecuta:

```bash
python main.py
```

2. Cargar Imagen: Arrastra una imagen/carpeta al centro o usa los botones de "Abrir".
3. Configurar:
  * Selecciona "Transparente" para quitar el fondo por completo
  * Selecciona "Color Sólido" y haz clic en "Elegir Color" para poner un fondo específico.
4. Procesar: Presiona el botón INICIAR PROCESO.
5. Resultado: Los archivos se guardarán en una nueva carpeta llamada RESULTADOS ubicada en el mismo lugar que tus archivos originales.

## 📂 Estructura del Código
* main.py: Contiene toda la lógica de la interfaz gráfica y el manejo de eventos.
* Procesar.py: Contiene la lógica externa de procesamiento de imagen y comunicación con la librería rembg.
