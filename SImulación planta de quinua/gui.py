import customtkinter as ctk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pandas as pd
import numpy as np
from simulation import run_simulation

# Configuración del tema de CustomTkinter
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Simulación Lotka-Volterra Animada - Planta de Quinua")
        self.geometry("1250x850")

        # Controladores de animación
        self.is_playing = False
        self.current_step = 0
        self.playback_speed = 1.0  # Velocidad por defecto (1x)
        
        # Datos calculados
        self.t_data = []
        self.x_data = []
        self.y_data = []

        # Configurar Grid principal
        self.grid_columnconfigure(0, weight=1, minsize=350)
        self.grid_columnconfigure(1, weight=3)
        self.grid_rowconfigure(0, weight=1)

        self.create_sidebar()
        self.create_main_area()
        self.init_plots()
        
        # Simulación inicial
        self.reset_simulation()

    def create_sidebar(self):
        self.sidebar = ctk.CTkFrame(self, corner_radius=15)
        self.sidebar.grid(row=0, column=0, padx=15, pady=15, sticky="nsew")
        self.sidebar.grid_columnconfigure(0, weight=1)

        title = ctk.CTkLabel(self.sidebar, text="Parámetros del Modelo", font=ctk.CTkFont(size=18, weight="bold"))
        title.grid(row=0, column=0, padx=20, pady=15)

        self.entries = {}
        row = 1
        
        params = [
            ("Stock Inicial Quinua (x0)", "10000", "kg"),
            ("Capacidad Inicial (y0)", "2000", "kg/día"),
            ("Tasa de Llegada (alfa)", "0.1", "1/día"),
            ("Tasa de Consumo (beta)", "0.00005", "1/capacidad-día"),
            ("Tasa de Conversión (delta)", "0.00002", "1/stock-día"),
            ("Tasa de Reducción (gamma)", "0.15", "1/día"),
            ("Tiempo Total (días)", "100", "días"),
            ("Iteraciones / Pasos", "400", "pasos")
        ]

        for label_text, default_val, unit in params:
            lbl = ctk.CTkLabel(self.sidebar, text=f"{label_text} [{unit}]:", anchor="w")
            lbl.grid(row=row, column=0, padx=20, pady=(3, 0), sticky="w")
            
            entry = ctk.CTkEntry(self.sidebar, placeholder_text=default_val)
            entry.insert(0, default_val)
            entry.grid(row=row+1, column=0, padx=20, pady=(0, 3), sticky="ew")
            self.entries[label_text] = entry
            row += 2

        # Selector de Velocidad de Reproducción
        lbl_speed = ctk.CTkLabel(self.sidebar, text="Velocidad de Simulación:", anchor="w")
        lbl_speed.grid(row=row, column=0, padx=20, pady=(10, 0), sticky="w")
        
        self.speed_selector = ctk.CTkOptionMenu(
            self.sidebar,
            values=["1x", "2x", "4x", "8x"],
            command=self.change_speed
        )
        self.speed_selector.set("1x")
        self.speed_selector.grid(row=row+1, column=0, padx=20, pady=(0, 10), sticky="ew")
        row += 2

        # Controles de Reproducción (Play/Pause y Reset)
        self.controls_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.controls_frame.grid(row=row, column=0, padx=20, pady=10, sticky="ew")
        self.controls_frame.grid_columnconfigure((0, 1), weight=1)

        self.btn_play = ctk.CTkButton(self.controls_frame, text="▶ Play", command=self.toggle_play)
        self.btn_play.grid(row=0, column=0, padx=5, pady=5, sticky="ew")

        self.btn_reset = ctk.CTkButton(self.controls_frame, text="🔄 Reset", fg_color="gray", hover_color="#555555", command=self.reset_simulation)
        self.btn_reset.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

    def change_speed(self, val):
        # Convertir a factor multiplicativo
        self.playback_speed = float(val.replace("x", ""))

    def create_main_area(self):
        self.main_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.main_frame.grid(row=0, column=1, padx=15, pady=15, sticky="nsew")
        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(0, weight=3)
        self.main_frame.grid_rowconfigure(1, weight=1)

        # Frame de Gráficos
        self.plot_frame = ctk.CTkFrame(self.main_frame, corner_radius=15)
        self.plot_frame.grid(row=0, column=0, padx=0, pady=(0, 10), sticky="nsew")

        # Frame de Tabla / Resumen
        self.data_frame = ctk.CTkFrame(self.main_frame, corner_radius=15)
        self.data_frame.grid(row=1, column=0, padx=0, pady=(10, 0), sticky="nsew")
        self.data_frame.grid_columnconfigure(0, weight=1)
        self.data_frame.grid_rowconfigure(0, weight=1)

        self.data_display = ctk.CTkTextbox(self.data_frame, font=ctk.CTkFont(family="Courier", size=12))
        self.data_display.grid(row=0, column=0, padx=15, pady=15, sticky="nsew")

    def init_plots(self):
        plt.style.use('dark_background')
        self.fig, (self.ax1, self.ax2) = plt.subplots(1, 2, figsize=(10, 4.8), dpi=110)
        self.fig.patch.set_facecolor('#2b2b2b')
        
        self.ax1.set_facecolor('#2b2b2b')
        self.line_x, = self.ax1.plot([], [], color='#1f77b4', label='Stock de Quinua (x)', linewidth=2)
        self.line_y, = self.ax1.plot([], [], color='#ff7f0e', label='Capacidad (y)', linewidth=2)
        self.ax1.set_xlabel('Tiempo (días)', color='white')
        self.ax1.set_ylabel('Cantidad / Capacidad', color='white')
        self.ax1.set_title('Evolución Temporal', color='white', fontweight='bold')
        self.ax1.legend(facecolor='#2b2b2b', edgecolor='none')
        self.ax1.grid(True, color='#444444', linestyle='--')
        self.ax1.tick_params(colors='white')

        self.txt_stock = self.ax1.text(0.05, 0.92, '', transform=self.ax1.transAxes, color='#1f77b4', fontweight='bold')
        self.txt_cap = self.ax1.text(0.05, 0.85, '', transform=self.ax1.transAxes, color='#ff7f0e', fontweight='bold')

        self.ax2.set_facecolor('#2b2b2b')
        self.line_phase, = self.ax2.plot([], [], color='#2ca02c', linewidth=2)
        self.point_phase, = self.ax2.plot([], [], 'ro', markersize=8)
        self.ax2.set_xlabel('Stock de Quinua (x)', color='white')
        self.ax2.set_ylabel('Capacidad Procesamiento (y)', color='white')
        self.ax2.set_title('Espacio de Fases (x vs y)', color='white', fontweight='bold')
        self.ax2.grid(True, color='#444444', linestyle='--')
        self.ax2.tick_params(colors='white')

        self.fig.tight_layout()

        self.canvas = FigureCanvasTkAgg(self.fig, master=self.plot_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

    def calculate_full_simulation(self):
        try:
            x0 = float(self.entries["Stock Inicial Quinua (x0)"].get())
            y0 = float(self.entries["Capacidad Inicial (y0)"].get())
            alpha = float(self.entries["Tasa de Llegada (alfa)"].get())
            beta = float(self.entries["Tasa de Consumo (beta)"].get())
            delta = float(self.entries["Tasa de Conversión (delta)"].get())
            gamma = float(self.entries["Tasa de Reducción (gamma)"].get())
            t_max = float(self.entries["Tiempo Total (días)"].get())
            steps = int(self.entries["Iteraciones / Pasos"].get())
        except ValueError:
            self.data_display.delete("1.0", "end")
            self.data_display.insert("1.0", "Error: Parámetros incorrectos.")
            return False

        self.t_all, self.x_all, self.y_all = run_simulation(x0, y0, alpha, beta, delta, gamma, t_max, steps)
        
        margin_x = (self.x_all.max() - self.x_all.min()) * 0.1 or 100
        margin_y = (self.y_all.max() - self.y_all.min()) * 0.1 or 100
        
        self.ax1.set_xlim(0, t_max)
        self.ax1.set_ylim(max(0, min(self.x_all.min(), self.y_all.min()) - margin_x), max(self.x_all.max(), self.y_all.max()) + margin_x)
        
        self.ax2.set_xlim(max(0, self.x_all.min() - margin_x), self.x_all.max() + margin_x)
        self.ax2.set_ylim(max(0, self.y_all.min() - margin_y), self.y_all.max() + margin_y)
        
        return True

    def reset_simulation(self):
        self.is_playing = False
        self.btn_play.configure(text="▶ Play")
        self.current_step = 0
        
        if self.calculate_full_simulation():
            self.t_data = []
            self.x_data = []
            self.y_data = []
            self.update_plots()
            self.update_numeric_display()

    def toggle_play(self):
        if self.is_playing:
            self.is_playing = False
            self.btn_play.configure(text="▶ Play")
        else:
            self.is_playing = True
            self.btn_play.configure(text="⏸ Pause")
            self.animate()

    def animate(self):
        if not self.is_playing:
            return

        if self.current_step < len(self.t_all):
            # Adaptamos el número de pasos por cuadro de renderizado según la velocidad seleccionada
            steps_to_advance = int(2 * self.playback_speed)
            
            for _ in range(steps_to_advance):
                if self.current_step < len(self.t_all):
                    self.t_data.append(self.t_all[self.current_step])
                    self.x_data.append(self.x_all[self.current_step])
                    self.y_data.append(self.y_all[self.current_step])
                    self.current_step += 1

            self.update_plots()
            self.update_numeric_display()
            
            self.after(15, self.animate)
        else:
            self.is_playing = False
            self.btn_play.configure(text="▶ Play")

    def update_plots(self):
        self.line_x.set_data(self.t_data, self.x_data)
        self.line_y.set_data(self.t_data, self.y_data)
        
        self.line_phase.set_data(self.x_data, self.y_data)
        if self.x_data:
            self.point_phase.set_data([self.x_data[-1]], [self.y_data[-1]])
            self.txt_stock.set_text(f"Stock Quinua: {self.x_data[-1]:,.1f} kg")
            self.txt_cap.set_text(f"Capac. Proc: {self.y_data[-1]:,.1f} kg/día")
        else:
            self.point_phase.set_data([], [])
            self.txt_stock.set_text('')
            self.txt_cap.set_text('')

        self.canvas.draw_idle()

    def update_numeric_display(self):
        if not self.x_data:
            return
            
        df = pd.DataFrame({
            'Tiempo (días)': self.t_data,
            'Stock Quinua (kg)': self.x_data,
            'Capacidad (kg/dia)': self.y_data
        })
        
        df_summary = df.tail(8).round(2)

        stats = f"--- SIMULACIÓN EN TIEMPO REAL ---\n"
        stats += f"Velocidad: {self.playback_speed:.0f}x | Día: {self.t_data[-1]:.1f} | Paso: {self.current_step}/{len(self.t_all)}\n"
        stats += f"Stock Quinua: {self.x_data[-1]:.2f} kg | Capacidad: {self.y_data[-1]:.2f} kg/día\n\n"
        stats += "Historial Reciente:\n"
        stats += df_summary.to_string(index=False)

        self.data_display.delete("1.0", "end")
        self.data_display.insert("1.0", stats)

if __name__ == "__main__":
    app = App()
    app.mainloop()
