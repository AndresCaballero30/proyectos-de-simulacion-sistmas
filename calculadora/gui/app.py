import customtkinter as ctk
from gui.generator_frame import GeneratorFrame
from gui.test_frame import TestFrame
from gui.about_frame import AboutFrame
from gui.roulette_frame import RouletteFrame

# Configuración del tema global de CustomTkinter
ctk.set_appearance_mode("Dark")  # Opciones: "System", "Dark", "Light"
ctk.set_default_color_theme("blue")  # Opciones: "blue", "green", "dark-blue"

class SimulationApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Configuración de la ventana
        self.title("Calculadora de Simulación y Pruebas Pseudoaleatorias")
        self.geometry("1100x700")
        self.minsize(1000, 650)

        # Estado global para compartir datos entre frames
        self.shared_data = {
            "generated_numbers": []
        }

        # Configuración del layout de la ventana (Grid de 1 fila x 2 columnas)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        self.sidebar_frame = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(5, weight=1) # Actualizado para empujar hacia abajo el menú de tema
        self.logo_container = ctk.CTkFrame(self.sidebar_frame, fg_color="transparent")
        self.logo_container.grid(row=0, column=0, padx=20, pady=(20, 15), sticky="ew")
        
        self.logo_label = ctk.CTkLabel(
            self.logo_container, 
            text="Simulación", 
            font=ctk.CTkFont(size=22, weight="bold")
        )
        self.logo_label.pack(anchor="w")
        
        self.subtitle_label = ctk.CTkLabel(
            self.logo_container, 
            text="Calculadora Estadística", 
            font=ctk.CTkFont(size=12, slant="italic")
        )
        self.subtitle_label.pack(anchor="w", pady=(2, 0))

        # Botones de navegación
        self.btn_generator = ctk.CTkButton(
            self.sidebar_frame, 
            text="Generadores", 
            anchor="w",
            command=self.show_generator_frame,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.btn_generator.grid(row=1, column=0, padx=20, pady=8, sticky="ew")

        self.btn_tests = ctk.CTkButton(
            self.sidebar_frame, 
            text="Pruebas Estadísticas", 
            anchor="w",
            command=self.show_test_frame,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.btn_tests.grid(row=2, column=0, padx=20, pady=8, sticky="ew")

        self.btn_roulette = ctk.CTkButton(
            self.sidebar_frame, 
            text="Ruleta de Casino", 
            anchor="w",
            command=self.show_roulette_frame,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.btn_roulette.grid(row=3, column=0, padx=20, pady=8, sticky="ew")

        self.btn_about = ctk.CTkButton(
            self.sidebar_frame, 
            text="Fórmulas e Info", 
            anchor="w",
            command=self.show_about_frame,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        self.btn_about.grid(row=4, column=0, padx=20, pady=8, sticky="ew")

        self.appearance_mode_label = ctk.CTkLabel(self.sidebar_frame, text="Tema:", anchor="w")
        self.appearance_mode_label.grid(row=6, column=0, padx=20, pady=(10, 0), sticky="w")
        
        self.appearance_mode_optionemenu = ctk.CTkOptionMenu(
            self.sidebar_frame, 
            values=["Dark", "Light", "System"],
            command=self.change_appearance_mode
        )
        self.appearance_mode_optionemenu.grid(row=7, column=0, padx=20, pady=(5, 20), sticky="ew")

        # ------------------ CONTENEDOR CENTRAL DE VISTAS ------------------
        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.grid(row=0, column=1, sticky="nsew", padx=15, pady=15)
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        # Inicialización de las vistas (Frames)
        self.frames = {}
        
        self.frames["generator"] = GeneratorFrame(parent=self.container, controller=self)
        self.frames["test"] = TestFrame(parent=self.container, controller=self)
        self.frames["roulette"] = RouletteFrame(parent=self.container, controller=self)
        self.frames["about"] = AboutFrame(parent=self.container, controller=self)

        # Posicionar todos los frames en el mismo espacio (se superponen y se muestran según corresponda)
        for frame in self.frames.values():
            frame.grid(row=0, column=0, sticky="nsew")

        # Mostrar por defecto el panel de generadores
        self.show_generator_frame()

    # Métodos de navegación
    def show_generator_frame(self):
        self._highlight_button(self.btn_generator)
        self.frames["generator"].tkraise()
        self.frames["generator"].on_show()

    def show_test_frame(self):
        self._highlight_button(self.btn_tests)
        self.frames["test"].tkraise()
        self.frames["test"].on_show()

    def show_roulette_frame(self):
        self._highlight_button(self.btn_roulette)
        self.frames["roulette"].tkraise()
        self.frames["roulette"].on_show()

    def show_about_frame(self):
        self._highlight_button(self.btn_about)
        self.frames["about"].tkraise()

    def _highlight_button(self, active_button):
        # Restablecer todos los botones a un color neutro
        self.btn_generator.configure(fg_color=["#3B8ED0", "#1F6AA5"]) # Colores por defecto en CTk
        self.btn_tests.configure(fg_color=["#3B8ED0", "#1F6AA5"])
        self.btn_roulette.configure(fg_color=["#3B8ED0", "#1F6AA5"])
        self.btn_about.configure(fg_color=["#3B8ED0", "#1F6AA5"])
        
        # Resaltar el botón activo cambiándole el color
        active_button.configure(fg_color=["#2D6A4F", "#1B4332"]) # Tono verde elegante para el botón activo

    def change_appearance_mode(self, new_appearance_mode: str):
        ctk.set_appearance_mode(new_appearance_mode)
