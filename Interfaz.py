import os
import sys
import glob
import threading
import customtkinter as ctk
from PIL import Image
from tkinter import messagebox, colorchooser
from rembg import new_session, remove
from tkinterdnd2 import TkinterDnD, DND_FILES
from Procesar import Procesar_Imagen_Personalizada # <--- Importamos tu función

# Soporte para Arrastrar y Soltar
class TkinterDnDCtk(ctk.CTk, TkinterDnD.DnDWrapper):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.TkdndVersion = TkinterDnD._require(self)

# --- Configuración Visual ---
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class App(TkinterDnDCtk):
    def __init__(self):
        super().__init__()

        self.title("AI Background Remover Pro")
        self.geometry("1100x750")
        
        # Variables de estado
        self.ruta_seleccionada = None
        self.es_carpeta = False
        self.color_fondo = (255, 255, 255, 255) # Blanco por defecto
        self.session_ai = None

        # Configuración de Grid Principal
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # ================= SIDEBAR (CONTROLES) =================
        self.sidebar = ctk.CTkFrame(self, width=280, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        
        # Título
        self.lbl_logo = ctk.CTkLabel(self.sidebar, text="Procesar\n Fotos", font=ctk.CTkFont(size=24, weight="bold"))
        self.lbl_logo.pack(pady=(30, 40))

        # Sección de Selección
        self.lbl_step1 = ctk.CTkLabel(self.sidebar, text="1. ENTRADA", font=ctk.CTkFont(weight="bold"))
        self.lbl_step1.pack(pady=(10, 5), padx=20, anchor="w")

        self.btn_folder = ctk.CTkButton(self.sidebar, text="📁 Abrir Carpeta", fg_color="#3b3b3b", command=self.seleccionar_carpeta)
        self.btn_folder.pack(pady=5, padx=20, fill="x")

        self.btn_file = ctk.CTkButton(self.sidebar, text="🖼️ Abrir Imagen", fg_color="#3b3b3b", command=self.seleccionar_imagen)
        self.btn_file.pack(pady=5, padx=20, fill="x")

        # Botón Quitar Selección
        self.btn_clear = ctk.CTkButton(self.sidebar, text="🗑️ Quitar Selección", fg_color="#c0392b", hover_color="#a93226", command=self.limpiar_seleccion)
        self.btn_clear.pack(pady=(20, 10), padx=20, fill="x")

        self.separator = ctk.CTkFrame(self.sidebar, height=2, fg_color="#444")
        self.separator.pack(fill="x", padx=20, pady=20)

        # Sección de Configuración
        self.lbl_step2 = ctk.CTkLabel(self.sidebar, text="2. ACABADO", font=ctk.CTkFont(weight="bold"))
        self.lbl_step2.pack(pady=(10, 5), padx=20, anchor="w")

        self.modo_var = ctk.StringVar(value="Color Sólido")
        self.seg_button = ctk.CTkSegmentedButton(self.sidebar, values=["Transparente", "Color Sólido"], variable=self.modo_var, command=self.actualizar_ui_modo)
        self.seg_button.pack(pady=10, padx=20, fill="x")

        self.btn_color = ctk.CTkButton(self.sidebar, text="🎨 Elegir Color", fg_color="white", text_color="black", command=self.elegir_color)
        self.btn_color.pack(pady=5, padx=20, fill="x")

        # --- BOTONES INFERIORES ---
        # Botón Salir
        self.btn_exit = ctk.CTkButton(self.sidebar, text="Cerrar Aplicación", fg_color="transparent", border_width=1, text_color="#999", command=self.cerrar_app)
        self.btn_exit.pack(side="bottom", pady=20, padx=20, fill="x")

        # Botón Iniciar
        self.btn_run = ctk.CTkButton(self.sidebar, text="INICIAR PROCESO", height=50, fg_color="#1a73e8", font=ctk.CTkFont(weight="bold"), command=self.iniciar_hilo)
        self.btn_run.pack(side="bottom", pady=(0, 10), padx=20, fill="x")

        # ================= ÁREA PRINCIPAL =================
        self.main_view = ctk.CTkFrame(self, fg_color="transparent")
        self.main_view.grid(row=0, column=1, sticky="nsew", padx=25, pady=25)
        self.main_view.grid_columnconfigure(0, weight=1)
        self.main_view.grid_rowconfigure(1, weight=1)

        # Header con info del archivo seleccionado
        self.info_frame = ctk.CTkFrame(self.main_view, height=60)
        self.info_frame.grid(row=0, column=0, sticky="ew", pady=(0, 20))
        self.lbl_status = ctk.CTkLabel(self.info_frame, text="Esperando archivo o carpeta...", font=ctk.CTkFont(slant="italic"))
        self.lbl_status.pack(pady=15, padx=20, side="left")

        # Zona Central (Vista Previa / Drop Zone)
        self.preview_area = ctk.CTkLabel(self.main_view, text="ARRASTRA TUS ARCHIVOS AQUÍ", fg_color=("#e0e0e0", "#1e1e1e"), corner_radius=15, font=ctk.CTkFont(size=16))
        self.preview_area.grid(row=1, column=0, sticky="nsew")
        
        # Registrar Drag & Drop
        self.preview_area.drop_target_register(DND_FILES)
        self.preview_area.dnd_bind('<<Drop>>', self.al_soltar)

        # Consola Log inferior
        self.txt_log = ctk.CTkTextbox(self.main_view, height=120, font=("Consolas", 11), corner_radius=10)
        self.txt_log.grid(row=2, column=0, sticky="ew", pady=(20, 0))

    # --- Función para soltar imagen ---
    def al_soltar(self, event):
        path = event.data.strip('{}')
        self.procesar_entrada(path)

    # --- Función para seleccionar carpeta ---
    def seleccionar_carpeta(self):
        path = ctk.filedialog.askdirectory()
        if path: self.procesar_entrada(path)
        
    # --- Función para seleccionar imagen ---
    def seleccionar_imagen(self):
        path = ctk.filedialog.askopenfilename(filetypes=[("Imágenes", "*.jpg *.png *.jpeg *.webp")])
        if path: self.procesar_entrada(path)

    # --- Función para procesamiento ---
    def procesar_entrada(self, path):
        self.ruta_seleccionada = path
        if os.path.isdir(path):
            self.es_carpeta = True
            count = len([f for f in os.listdir(path) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.webp'))])
            self.lbl_status.configure(text=f"📂 Carpeta: {os.path.basename(path)} ({count} imágenes)")
            self.preview_area.configure(image=None, text=f"Modo Carpeta Activado\n\n{count} archivos detectados")
        else:
            self.es_carpeta = False
            self.lbl_status.configure(text=f"🖼️ Imagen: {os.path.basename(path)}")
            self.mostrar_preview(path)
        self.log(f"Cargado: {path}")

    # --- Función para mostrar la vista previa ---
    def mostrar_preview(self, path):
        img = Image.open(path)
        ratio = min(600/img.width, 400/img.height) # Re-escalar para la vista previa manteniendo proporción
        new_size = (int(img.width * ratio), int(img.height * ratio))
        img_tk = ctk.CTkImage(light_image=img, dark_image=img, size=new_size)
        self.preview_area.configure(image=img_tk, text="")

    # --- Función para limpiar la seleccion ---
    def limpiar_seleccion(self):
        self.ruta_seleccionada = None
        self.lbl_status.configure(text="Esperando archivo o carpeta...")
        self.preview_area.configure(image=None, text="ARRASTRA TUS ARCHIVOS AQUÍ")
        self.log("Selección eliminada.")

    # --- Función para escoger el color ---
    def elegir_color(self):
        color = colorchooser.askcolor(title="Fondo para las fotos")
        if color[1]:
            self.color_fondo = (*[int(c) for c in color[0]], 255)
            self.btn_color.configure(fg_color=color[1])

    # --- Función para actualizar la consola ---
    def actualizar_ui_modo(self, modo):
        if modo == "Transparente":
            self.btn_color.configure(state="disabled", fg_color="transparent", text="N/A")
        else:
            self.btn_color.configure(state="normal", fg_color="white", text="🎨 Elegir Color")

    # --- Función para log ---
    def log(self, msj):
        self.txt_log.insert("end", f"> {msj}\n")
        self.txt_log.see("end")

    # --- Función para salir ---
    def cerrar_app(self):
        if messagebox.askokcancel("Salir", "¿Deseas cerrar la aplicación?"):
            self.destroy()
            sys.exit()

    # --- Función para los hilos ---
    def iniciar_hilo(self):
        if not self.ruta_seleccionada:
            messagebox.showwarning("Aviso", "Primero selecciona una imagen o carpeta.")
            return
        threading.Thread(target=self.ejecutar_procesamiento, daemon=True).start()

    # --- Función para iniciar la ejecución ---
    def ejecutar_procesamiento(self):
        self.btn_run.configure(state="disabled", text="⚡ PROCESANDO...")
        try:
            # 1. Cargar Sesión si no existe
            if not self.session_ai:
                self.log("Iniciando IA...")
                self.session_ai = new_session()

            # 2. Preparar lista de archivos
            archivos = []
            if self.es_carpeta:
                for ext in ('*.jpg', '*.jpeg', '*.png', '*.webp'):
                    archivos.extend(glob.glob(os.path.join(self.ruta_seleccionada, ext)))
                dest_root = os.path.join(self.ruta_seleccionada, "RESULTADOS")
            else:
                archivos = [self.ruta_seleccionada]
                dest_root = os.path.join(os.path.dirname(self.ruta_seleccionada), "RESULTADOS")

            os.makedirs(dest_root, exist_ok=True)
            # Determinamos el color basado en la UI
            color_a_enviar = self.color_fondo if self.modo_var.get() == "Color Sólido" else None
            
            # 3. LLAMADA A LA FUNCIÓN EXTERNA
            for i, file_path in enumerate(archivos):
                nombre_base = os.path.basename(file_path)
                self.log(f"[{i+1}/{len(archivos)}] Procesando: {nombre_base}")
                
                # LLAMADA A TU FUNCIÓN EXTERNA
                exito, mensaje = Procesar_Imagen_Personalizada(
                    self.session_ai, 
                    file_path, 
                    dest_root, 
                    bg_color=color_a_enviar
                )
                
                if exito:
                    self.log(f"  ✅ {mensaje}")
                else:
                    self.log(f"  ❌ Error: {mensaje}")

            self.log(f"✅ FINALIZADO. Carpeta: {dest_root}")
            messagebox.showinfo("Éxito", "Proceso completado.")

        except Exception as e:
            self.log(f"❌ Error crítico: {e}")
        finally:
            self.btn_run.configure(state="normal", text="INICIAR PROCESO")