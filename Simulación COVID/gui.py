import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
import numpy as np
from PIL import Image, ImageTk
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from simulation import CovidSimulation, SANA, INFECTADA, RECUPERADA, FALLECIDA, VACIA

# Colores visuales
COLORS_RGB = {
    SANA: (52, 152, 219),        # Azul suave (#3498db)
    INFECTADA: (231, 76, 60),    # Rojo brillante (#e74c3c)
    RECUPERADA: (46, 204, 113),  # Verde esmeralda (#2ecc71)
    FALLECIDA: (127, 140, 141),   # Gris (#7f8c8d)
    VACIA: (30, 30, 30)          # Gris muy oscuro (#1e1e1e)
}

COLORS_HEX = {
    SANA: "#3498db",
    INFECTADA: "#e74c3c",
    RECUPERADA: "#2ecc71",
    FALLECIDA: "#7f8c8d",
    VACIA: "#1e1e1e"
}

class CovidApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Configuración de la ventana principal
        self.title("Simulación de Propagación de COVID-19 - Autómatas Celulares")
        self.geometry("1350x750")
        
        # Configurar tema oscuro por defecto
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        # Inicializar variables de simulación con valores por defecto
        self.mode_var = tk.StringVar(value="matriz") # "matriz" o "fila"
        self.grid_size = 50
        self.initial_infected = 10
        self.transmission_prob = 0.25
        self.recovery_time = 14
        self.mortality_prob = 0.03
        self.loss_immunity_prob = 0.0
        self.density = 0.70
        self.mobility_prob = 0.30
        
        self.mask_efficiency = 0.60
        self.masks_active = False
        self.vaccination_rate = 0.005
        self.vaccination_active = False
        
        self.sim = CovidSimulation(
            width=self.grid_size, height=self.grid_size,
            initial_infected=self.initial_infected,
            transmission_prob=self.transmission_prob,
            recovery_time=self.recovery_time,
            mortality_prob=self.mortality_prob,
            loss_immunity_prob=self.loss_immunity_prob,
            density=self.density,
            mobility_prob=self.mobility_prob,
            mask_efficiency=self.mask_efficiency,
            masks_active=self.masks_active,
            vaccination_rate=self.vaccination_rate,
            vaccination_active=self.vaccination_active,
            mode=self.mode_var.get()
        )
        
        self.running = False
        self.delay = 100  # ms entre iteraciones
        
        # Construcción de la Interfaz
        self.setup_ui()
        self.update_canvas()
        self.update_stats()
        self.setup_plot()
        
    def setup_ui(self):
        # Configurar grid principal (1 fila, 3 columnas)
        self.grid_columnconfigure(0, weight=1, minsize=320)  # Panel parámetros
        self.grid_columnconfigure(1, weight=2, minsize=520)  # Panel simulación (canvas)
        self.grid_columnconfigure(2, weight=2, minsize=480)  # Panel gráficas y estadísticas
        self.grid_rowconfigure(0, weight=1)
        
        # ----------------------------------------------------
        # COLUMNA 1: PANEL DE PARÁMETROS (IZQUIERDA)
        # ----------------------------------------------------
        self.param_frame = ctk.CTkFrame(self, corner_radius=15)
        self.param_frame.grid(row=0, column=0, padx=15, pady=15, sticky="nsew")
        
        # Scrollable Frame para albergar todos los parámetros
        self.scroll_frame = ctk.CTkScrollableFrame(self.param_frame, label_text="Configuración del Modelo", label_font=("Helvetica", 16, "bold"))
        self.scroll_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Sección Población
        self.create_section_title(self.scroll_frame, "Población y Entorno")

        # Selector de Modo (Matriz o Fila)
        lbl_modo = ctk.CTkLabel(self.scroll_frame, text="Modo de Estructura", font=("Helvetica", 12, "bold"))
        lbl_modo.pack(pady=(4, 2), anchor="w", padx=10)
        self.mode_selector = ctk.CTkSegmentedButton(self.scroll_frame, values=["matriz", "fila"], variable=self.mode_var, command=self.change_mode)
        self.mode_selector.pack(pady=(0, 8), fill="x", padx=10)
        
        self.size_var = tk.IntVar(value=self.grid_size)
        self.create_slider(self.scroll_frame, "Tamaño de Cuadrícula / Fila", self.size_var, 20, 100, self.update_size_label)
        self.size_label = self.create_value_label(self.scroll_frame, f"{self.grid_size} x {self.grid_size}" if self.mode_var.get() == "matriz" else f"1 x {self.grid_size}")
        
        self.density_var = tk.DoubleVar(value=self.density)
        self.create_slider(self.scroll_frame, "Densidad de Población", self.density_var, 0.1, 1.0, self.update_density_label)
        self.density_label = self.create_value_label(self.scroll_frame, f"{self.density * 100:.0f}% de la rejilla" if self.mode_var.get() == "matriz" else f"{self.density * 100:.0f}% de la fila")
        
        self.mobility_var = tk.DoubleVar(value=self.mobility_prob)
        self.create_slider(self.scroll_frame, "Movilidad Diaria", self.mobility_var, 0.0, 1.0, self.update_mobility_label)
        self.mobility_label = self.create_value_label(self.scroll_frame, f"{self.mobility_prob * 100:.0f}% de prob.")

        # Sección Epidémica
        self.create_section_title(self.scroll_frame, "Parámetros del Virus")
        
        self.infected_var = tk.IntVar(value=self.initial_infected)
        self.create_slider(self.scroll_frame, "Infectados Iniciales", self.infected_var, 1, 100, self.update_infected_label)
        self.infected_label = self.create_value_label(self.scroll_frame, f"{self.initial_infected} personas")
        
        self.trans_var = tk.DoubleVar(value=self.transmission_prob)
        self.create_slider(self.scroll_frame, "Probabilidad Contagio", self.trans_var, 0.01, 1.0, self.update_trans_label)
        self.trans_label = self.create_value_label(self.scroll_frame, f"{self.transmission_prob * 100:.1f}% al contacto")
        
        self.recovery_var = tk.IntVar(value=self.recovery_time)
        self.create_slider(self.scroll_frame, "Tiempo Recuperación", self.recovery_var, 3, 30, self.update_recovery_label)
        self.recovery_label = self.create_value_label(self.scroll_frame, f"{self.recovery_time} días")
        
        self.mortality_var = tk.DoubleVar(value=self.mortality_prob)
        self.create_slider(self.scroll_frame, "Mortalidad del Virus", self.mortality_var, 0.0, 0.5, self.update_mortality_label)
        self.mortality_label = self.create_value_label(self.scroll_frame, f"{self.mortality_prob * 100:.1f}% del total")

        self.immunity_loss_var = tk.DoubleVar(value=self.loss_immunity_prob)
        self.create_slider(self.scroll_frame, "Pérdida Inmunidad (SIRS)", self.immunity_loss_var, 0.0, 0.1, self.update_immunity_loss_label)
        self.immunity_loss_label = self.create_value_label(self.scroll_frame, f"{self.loss_immunity_prob * 100:.1f}% diario")

        # Sección Medidas Preventivas
        self.create_section_title(self.scroll_frame, "Intervenciones y Control")
        
        # Mascarillas
        self.mask_active_var = tk.BooleanVar(value=self.masks_active)
        self.mask_switch = ctk.CTkSwitch(self.scroll_frame, text="Uso Obligatorio de Mascarilla", variable=self.mask_active_var, command=self.apply_intervention_params)
        self.mask_switch.pack(pady=5, fill="x", padx=10)
        
        self.mask_eff_var = tk.DoubleVar(value=self.mask_efficiency)
        self.create_slider(self.scroll_frame, "Eficacia de Mascarilla", self.mask_eff_var, 0.0, 1.0, self.update_mask_eff_label)
        self.mask_eff_label = self.create_value_label(self.scroll_frame, f"{self.mask_efficiency * 100:.0f}% reducción contagios")

        # Vacunación
        self.vac_active_var = tk.BooleanVar(value=self.vaccination_active)
        self.vac_switch = ctk.CTkSwitch(self.scroll_frame, text="Plan de Vacunación Activo", variable=self.vac_active_var, command=self.apply_intervention_params)
        self.vac_switch.pack(pady=5, fill="x", padx=10)
        
        self.vac_rate_var = tk.DoubleVar(value=self.vaccination_rate)
        self.create_slider(self.scroll_frame, "Tasa Vacunación Diaria", self.vac_rate_var, 0.001, 0.05, self.update_vac_rate_label)
        self.vac_rate_label = self.create_value_label(self.scroll_frame, f"{self.vaccination_rate * 100:.2f}% de sanos / día")

        # Botón Aplicar y Reiniciar
        self.apply_btn = ctk.CTkButton(self.param_frame, text="Reiniciar con Parámetros", command=self.restart_simulation, font=("Helvetica", 14, "bold"), fg_color="#34495e", hover_color="#2c3e50")
        self.apply_btn.pack(side="bottom", fill="x", padx=15, pady=15)
        
        # ----------------------------------------------------
        # COLUMNA 2: VISUALIZACIÓN DEL MAPA (CENTRO)
        # ----------------------------------------------------
        self.visual_frame = ctk.CTkFrame(self, corner_radius=15)
        self.visual_frame.grid(row=0, column=1, padx=15, pady=15, sticky="nsew")
        
        self.title_label = ctk.CTkLabel(self.visual_frame, text="Propagación en la Rejilla", font=("Helvetica", 18, "bold"))
        self.title_label.pack(pady=15)
        
        # Canvas de Simulación
        self.canvas_size = 460
        self.canvas_frame = ctk.CTkFrame(self.visual_frame, width=self.canvas_size, height=self.canvas_size, fg_color="#111111")
        self.canvas_frame.pack(padx=20, pady=5)
        
        self.canvas = tk.Canvas(self.canvas_frame, width=self.canvas_size, height=self.canvas_size, bg="#1a1a1a", bd=0, highlightthickness=0)
        self.canvas.pack(padx=5, pady=5)
        
        # Panel de Controles inferior
        self.control_frame = ctk.CTkFrame(self.visual_frame, fg_color="transparent")
        self.control_frame.pack(pady=20, fill="x", padx=20)
        
        self.play_btn = ctk.CTkButton(self.control_frame, text="Iniciar", width=100, command=self.toggle_simulation, fg_color="#2ecc71", hover_color="#27ae60", text_color="white", font=("Helvetica", 13, "bold"))
        self.play_btn.grid(row=0, column=0, padx=5)
        
        self.step_btn = ctk.CTkButton(self.control_frame, text="Paso a Paso", width=100, command=self.single_step, fg_color="#3498db", hover_color="#2980b9", text_color="white", font=("Helvetica", 13, "bold"))
        self.step_btn.grid(row=0, column=1, padx=5)
        
        self.reset_btn = ctk.CTkButton(self.control_frame, text="Reiniciar", width=100, command=self.reset_simulation, fg_color="#e74c3c", hover_color="#c0392b", text_color="white", font=("Helvetica", 13, "bold"))
        self.reset_btn.grid(row=0, column=2, padx=5)
        
        # Control deslizante de velocidad
        self.speed_var = tk.IntVar(value=100)
        self.speed_label = ctk.CTkLabel(self.control_frame, text="Retardo: 100 ms", font=("Helvetica", 11))
        self.speed_label.grid(row=0, column=3, padx=10)
        
        self.speed_slider = ctk.CTkSlider(self.control_frame, from_=20, to=1000, variable=self.speed_var, command=self.update_speed, width=120)
        self.speed_slider.grid(row=0, column=4, padx=5)

        # ----------------------------------------------------
        # COLUMNA 3: ESTADÍSTICAS Y GRÁFICAS (DERECHA)
        # ----------------------------------------------------
        self.stats_frame = ctk.CTkFrame(self, corner_radius=15)
        self.stats_frame.grid(row=0, column=2, padx=15, pady=15, sticky="nsew")
        
        self.stats_title = ctk.CTkLabel(self.stats_frame, text="Estado e Historial Temporal", font=("Helvetica", 18, "bold"))
        self.stats_title.pack(pady=15)
        
        # Tarjetas de contadores rápidos
        self.cards_frame = ctk.CTkFrame(self.stats_frame, fg_color="transparent")
        self.cards_frame.pack(fill="x", padx=15, pady=5)
        
        # Grid para 2x3 de estadísticas
        self.cards_frame.grid_columnconfigure((0, 1), weight=1)
        self.cards_frame.grid_rowconfigure((0, 1, 2), weight=1)
        
        # Inicializar etiquetas para estadísticas
        self.stat_sanas = self.create_stat_card(self.cards_frame, "Sanas (Susceptibles)", COLORS_HEX[SANA], 0, 0)
        self.stat_infectadas = self.create_stat_card(self.cards_frame, "Infectadas", COLORS_HEX[INFECTADA], 0, 1)
        self.stat_recuperadas = self.create_stat_card(self.cards_frame, "Recuperadas", COLORS_HEX[RECUPERADA], 1, 0)
        self.stat_fallecidas = self.create_stat_card(self.cards_frame, "Fallecidas", COLORS_HEX[FALLECIDA], 1, 1)
        self.stat_dia = self.create_stat_card(self.cards_frame, "Día Simulado", "#f1c40f", 2, 0)
        self.stat_total = self.create_stat_card(self.cards_frame, "Población Total", "#ecf0f1", 2, 1)
        
        # Espacio para el gráfico de Matplotlib
        self.plot_container = ctk.CTkFrame(self.stats_frame, fg_color="#181818")
        self.plot_container.pack(fill="both", expand=True, padx=15, pady=15)
        
    # Helpers para construir componentes UI
    def create_section_title(self, parent, text):
        lbl = ctk.CTkLabel(parent, text=text, font=("Helvetica", 14, "bold"), text_color="#3498db")
        lbl.pack(pady=(12, 4), anchor="w", padx=10)
        
    def create_slider(self, parent, text, variable, from_val, to_val, command):
        lbl = ctk.CTkLabel(parent, text=text, font=("Helvetica", 12))
        lbl.pack(pady=(4, 0), anchor="w", padx=10)
        slider = ctk.CTkSlider(parent, from_=from_val, to=to_val, variable=variable, command=command)
        slider.pack(pady=(0, 2), fill="x", padx=10)
        
    def create_value_label(self, parent, text):
        lbl = ctk.CTkLabel(parent, text=text, font=("Helvetica", 11, "italic"), text_color="#bdc3c7")
        lbl.pack(pady=(0, 8), anchor="e", padx=12)
        return lbl
        
    def create_stat_card(self, parent, title, color_hex, row, col):
        card = ctk.CTkFrame(parent, border_width=2, border_color=color_hex, height=60, corner_radius=10)
        card.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")
        card.grid_propagate(False)
        
        lbl_title = ctk.CTkLabel(card, text=title, font=("Helvetica", 10, "bold"), text_color=color_hex)
        lbl_title.pack(pady=(4, 0))
        
        lbl_val = ctk.CTkLabel(card, text="0", font=("Helvetica", 16, "bold"), text_color="#ffffff")
        lbl_val.pack(pady=(0, 4))
        return lbl_val
        
    def change_mode(self, value):
        """Manejador para el cambio de modo de estructura."""
        self.update_size_label(self.size_var.get())
        self.update_density_label(self.density_var.get())
        self.restart_simulation()

    # ----------------------------------------------------
    # ACTUALIZACIÓN DE ETIQUETAS DE PARÁMETROS
    # ----------------------------------------------------
    def update_size_label(self, value):
        self.grid_size = int(float(value))
        if self.mode_var.get() == "fila":
            self.size_label.configure(text=f"1 x {self.grid_size}")
        else:
            self.size_label.configure(text=f"{self.grid_size} x {self.grid_size}")
        
    def update_density_label(self, value):
        self.density = float(value)
        if self.mode_var.get() == "fila":
            self.density_label.configure(text=f"{self.density * 100:.0f}% de la fila")
        else:
            self.density_label.configure(text=f"{self.density * 100:.0f}% de la rejilla")
        
    def update_mobility_label(self, value):
        self.mobility_prob = float(value)
        self.mobility_label.configure(text=f"{self.mobility_prob * 100:.0f}% de prob.")
        
    def update_infected_label(self, value):
        self.initial_infected = int(float(value))
        self.infected_label.configure(text=f"{self.initial_infected} personas")
        
    def update_trans_label(self, value):
        self.transmission_prob = float(value)
        self.trans_label.configure(text=f"{self.transmission_prob * 100:.1f}% al contacto")
        
    def update_recovery_label(self, value):
        self.recovery_time = int(float(value))
        self.recovery_label.configure(text=f"{self.recovery_time} días")
        
    def update_mortality_label(self, value):
        self.mortality_prob = float(value)
        self.mortality_label.configure(text=f"{self.mortality_prob * 100:.1f}% del total")
        
    def update_immunity_loss_label(self, value):
        self.loss_immunity_prob = float(value)
        self.immunity_loss_label.configure(text=f"{self.loss_immunity_prob * 100:.1f}% diario")
        
    def update_mask_eff_label(self, value):
        self.mask_efficiency = float(value)
        self.mask_eff_label.configure(text=f"{self.mask_efficiency * 100:.0f}% reducción contagios")
        
    def update_vac_rate_label(self, value):
        self.vaccination_rate = float(value)
        self.vac_rate_label.configure(text=f"{self.vaccination_rate * 100:.2f}% de sanos / día")
        
    def update_speed(self, value):
        self.delay = int(float(value))
        self.speed_label.configure(text=f"Retardo: {self.delay} ms")

    # ----------------------------------------------------
    # LÓGICA DE CONTROL Y RENDERIZADO
    # ----------------------------------------------------
    def apply_intervention_params(self):
        """Aplica interacciones como mascarillas y vacunas en tiempo real."""
        self.sim.masks_active = self.mask_active_var.get()
        self.sim.mask_efficiency = self.mask_eff_var.get()
        self.sim.vaccination_active = self.vac_active_var.get()
        self.sim.vaccination_rate = self.vac_rate_var.get()

    def update_canvas(self):
        """Genera y dibuja la representación visual de la cuadrícula de simulación de forma optimizada."""
        h, w = self.sim.height, self.sim.width
        
        # Crear matriz de color a partir de la simulación
        img_array = np.zeros((h, w, 3), dtype=np.uint8)
        for state, rgb in COLORS_RGB.items():
            img_array[self.sim.grid == state] = rgb
            
        # Convertir a imagen de PIL
        img = Image.fromarray(img_array, 'RGB')
        
        # Redimensionar al tamaño del canvas usando interpolación limpia
        # En modo fila, estiramos la fila verticalmente para que sea más visible en el canvas cuadrado
        img_resized = img.resize((self.canvas_size, self.canvas_size), Image.NEAREST)
        
        # Mantener la referencia a la imagen en tk
        self.tk_image = ImageTk.PhotoImage(image=img_resized)
        
        # Dibujar en el canvas
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, anchor="nw", image=self.tk_image)
        
    def update_stats(self):
        stats = self.sim.get_stats()
        self.stat_sanas.configure(text=str(stats['sanas']))
        self.stat_infectadas.configure(text=str(stats['infectadas']))
        self.stat_recuperadas.configure(text=str(stats['recuperadas']))
        self.stat_fallecidas.configure(text=str(stats['fallecidas']))
        self.stat_dia.configure(text=str(stats['dia']))
        self.stat_total.configure(text=str(stats['total_poblacion']))

    def setup_plot(self):
        """Inicializa el gráfico de Matplotlib interactivo embebido."""
        self.fig = Figure(figsize=(5, 3), dpi=100, facecolor='#181818')
        self.ax = self.fig.add_subplot(111)
        self.ax.set_facecolor('#181818')
        
        # Estilos del gráfico
        self.ax.spines['bottom'].set_color('#555555')
        self.ax.spines['top'].set_color('#181818')
        self.ax.spines['right'].set_color('#181818')
        self.ax.spines['left'].set_color('#555555')
        self.ax.tick_params(axis='x', colors='#cccccc', labelsize=8)
        self.ax.tick_params(axis='y', colors='#cccccc', labelsize=8)
        self.ax.set_xlabel("Días / Pasos", color="#cccccc", fontsize=9)
        self.ax.set_ylabel("Individuos", color="#cccccc", fontsize=9)
        self.ax.grid(True, color="#333333", linestyle="--", linewidth=0.5)
        
        # Incrustar en Tkinter
        self.canvas_plot = FigureCanvasTkAgg(self.fig, master=self.plot_container)
        self.canvas_plot.get_tk_widget().pack(fill="both", expand=True)
        self.update_plot()

    def update_plot(self):
        """Redibuja las curvas SIRD en el gráfico."""
        self.ax.clear()
        self.ax.set_facecolor('#181818')
        self.ax.grid(True, color="#333333", linestyle="--", linewidth=0.5)
        
        hist = self.sim.history
        days = hist['days']
        
        # Dibujar líneas correspondientes
        self.ax.plot(days, hist['sanas'], label="Sanas", color=COLORS_HEX[SANA], linewidth=2)
        self.ax.plot(days, hist['infectadas'], label="Infectados", color=COLORS_HEX[INFECTADA], linewidth=2)
        self.ax.plot(days, hist['recuperadas'], label="Recuperados", color=COLORS_HEX[RECUPERADA], linewidth=2)
        self.ax.plot(days, hist['fallecidas'], label="Fallecidos", color=COLORS_HEX[FALLECIDA], linewidth=2)
        
        self.ax.legend(facecolor='#181818', edgecolor='#333333', labelcolor='#ffffff', fontsize=8, loc='upper right')
        
        self.ax.set_xlabel("Días / Pasos", color="#cccccc", fontsize=9)
        self.ax.set_ylabel("Individuos", color="#cccccc", fontsize=9)
        self.ax.spines['bottom'].set_color('#555555')
        self.ax.spines['top'].set_color('#181818')
        self.ax.spines['right'].set_color('#181818')
        self.ax.spines['left'].set_color('#555555')
        self.ax.tick_params(axis='x', colors='#cccccc', labelsize=8)
        self.ax.tick_params(axis='y', colors='#cccccc', labelsize=8)
        
        # Evitar sobrecargar recursos de dibujo
        self.canvas_plot.draw_idle()

    # ----------------------------------------------------
    # FLUJO DE LA SIMULACIÓN
    # ----------------------------------------------------
    def toggle_simulation(self):
        """Alterna el estado de reproducción de la simulación."""
        if self.running:
            self.running = False
            self.play_btn.configure(text="Iniciar", fg_color="#2ecc71", hover_color="#27ae60")
        else:
            self.running = True
            self.play_btn.configure(text="Pausar", fg_color="#e67e22", hover_color="#d35400")
            self.run_simulation_loop()

    def run_simulation_loop(self):
        """Bucle recurrente que avanza la simulación automáticamente."""
        if self.running:
            self.single_step()
            self.after(self.delay, self.run_simulation_loop)

    def single_step(self):
        """Avanza y dibuja un único día."""
        # Aplicar intervenciones activas de forma segura
        self.apply_intervention_params()
        
        self.sim.step()
        self.update_canvas()
        self.update_stats()
        self.update_plot()
        
        # Parar si ya no hay infectados
        stats = self.sim.get_stats()
        if stats['infectadas'] == 0 and self.running:
            self.toggle_simulation()
            messagebox.showinfo("Simulación Finalizada", f"La epidemia ha terminado en el día {stats['dia']}. No quedan personas infectadas.")

    def reset_simulation(self):
        """Restablece el estado de la simulación actual conservando parámetros actuales."""
        if self.running:
            self.toggle_simulation()
        self.sim.reset()
        self.update_canvas()
        self.update_stats()
        self.update_plot()

    def restart_simulation(self):
        """Crea una nueva simulación aplicando los parámetros que se configuraron en el panel."""
        if self.running:
            self.toggle_simulation()
            
        # Re-inicializar simulación con los valores actuales de los sliders
        self.grid_size = self.size_var.get()
        self.initial_infected = self.infected_var.get()
        self.transmission_prob = self.trans_var.get()
        self.recovery_time = self.recovery_var.get()
        self.mortality_prob = self.mortality_var.get()
        self.loss_immunity_prob = self.immunity_loss_var.get()
        self.density = self.density_var.get()
        self.mobility_prob = self.mobility_var.get()
        
        self.masks_active = self.mask_active_var.get()
        self.mask_efficiency = self.mask_eff_var.get()
        self.vaccination_active = self.vac_active_var.get()
        self.vaccination_rate = self.vac_rate_var.get()
        
        # Validaciones de seguridad
        total_cells = self.grid_size if self.mode_var.get() == "fila" else (self.grid_size * self.grid_size)
        num_people = int(total_cells * self.density)
        if self.initial_infected > num_people:
            self.initial_infected = max(1, num_people // 2)
            self.infected_var.set(self.initial_infected)
            self.infected_label.configure(text=f"{self.initial_infected} personas")
            messagebox.showwarning("Ajuste de Parámetros", f"El número de infectados iniciales excede el tamaño de la población. Se ajustó a {self.initial_infected}.")
            
        self.sim = CovidSimulation(
            width=self.grid_size, height=self.grid_size,
            initial_infected=self.initial_infected,
            transmission_prob=self.transmission_prob,
            recovery_time=self.recovery_time,
            mortality_prob=self.mortality_prob,
            loss_immunity_prob=self.loss_immunity_prob,
            density=self.density,
            mobility_prob=self.mobility_prob,
            mask_efficiency=self.mask_efficiency,
            masks_active=self.masks_active,
            vaccination_rate=self.vaccination_rate,
            vaccination_active=self.vaccination_active,
            mode=self.mode_var.get()
        )
        
        self.update_canvas()
        self.update_stats()
        self.update_plot()

if __name__ == "__main__":
    app = CovidApp()
    app.mainloop()
