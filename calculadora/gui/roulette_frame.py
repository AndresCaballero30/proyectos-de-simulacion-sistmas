import customtkinter as ctk
import random
import math
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# Orden oficial de la Ruleta Europea (37 números)
ROULETTE_NUMBERS = [
    0, 32, 15, 19, 4, 21, 2, 25, 17, 34, 6, 27, 13, 36, 11, 30, 8, 23, 
    10, 5, 24, 16, 33, 1, 20, 14, 31, 9, 22, 18, 29, 7, 28, 12, 35, 3, 26
]

# Números rojos de la ruleta europea
RED_NUMBERS = {1, 3, 5, 7, 9, 12, 14, 16, 18, 19, 21, 23, 25, 27, 30, 32, 34, 36}

def get_number_color(num):
    if num == 0:
        return "green"
    return "red" if num in RED_NUMBERS else "black"

class RouletteFrame(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        # Estado del juego manual
        self.balance = 1000
        self.is_spinning = False
        self.spin_angle = 0
        self.target_angle = 0
        self.spin_speed = 0
        self.winning_number = None

        # Historial de giros
        self.history = []

        # Configurar Grid principal del Frame
        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Título de la pestaña
        title_label = ctk.CTkLabel(
            self, 
            text="Simulación de Ruleta de Casino", 
            font=ctk.CTkFont(size=22, weight="bold")
        )
        title_label.grid(row=0, column=0, padx=20, pady=(15, 5), sticky="w")

        # Tabs de opciones: Juego Manual vs Simulación Monte Carlo
        self.tabview = ctk.CTkTabview(self)
        self.tabview.grid(row=1, column=0, sticky="nsew", padx=15, pady=10)
        
        self.tab_manual = self.tabview.add("Juego Interactivo")
        self.tab_montecarlo = self.tabview.add("Simulación de Monte Carlo")

        self.setup_manual_tab()
        self.setup_montecarlo_tab()

    # =========================================================================
    #                    PANELES Y ESTRUCTURA: JUEGO MANUAL
    # =========================================================================
    def setup_manual_tab(self):
        # Grid para el Tab Manual: Izquierda (Apuestas y Saldo), Derecha (Ruleta Visual)
        self.tab_manual.grid_columnconfigure(0, weight=1)
        self.tab_manual.grid_columnconfigure(1, weight=1)
        self.tab_manual.grid_rowconfigure(0, weight=1)

        # ---- Panel Izquierdo: Control de Apuestas ----
        left_panel = ctk.CTkFrame(self.tab_manual)
        left_panel.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        left_panel.grid_columnconfigure(0, weight=1)
        left_panel.grid_rowconfigure(4, weight=1) # Relleno para empujar el historial abajo

        # Info del Saldo
        self.balance_frame = ctk.CTkFrame(left_panel, fg_color="transparent")
        self.balance_frame.grid(row=0, column=0, padx=15, pady=(15, 10), sticky="ew")
        
        self.lbl_balance = ctk.CTkLabel(
            self.balance_frame, 
            text=f"Saldo actual: ${self.balance}", 
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color="#2D6A4F"
        )
        self.lbl_balance.pack(side="left")

        self.btn_reset_balance = ctk.CTkButton(
            self.balance_frame,
            text="Reiniciar Saldo ($1000)",
            width=140,
            fg_color="#457B9D",
            hover_color="#1D3557",
            command=self.reset_balance
        )
        self.btn_reset_balance.pack(side="right")

        # Contenedor de Configuración de Apuesta
        bet_config_frame = ctk.CTkFrame(left_panel)
        bet_config_frame.grid(row=1, column=0, padx=15, pady=10, sticky="ew")
        bet_config_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(bet_config_frame, text="Tipo de Apuesta:", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.bet_type_menu = ctk.CTkOptionMenu(
            bet_config_frame,
            values=["Rojo", "Negro", "Par", "Impar", "Número Específico", "Falta (1-18)", "Pasa (19-36)"],
            command=self.on_bet_type_change
        )
        self.bet_type_menu.grid(row=0, column=1, padx=10, pady=10, sticky="ew")

        # Campo para el número específico (oculto por defecto)
        self.lbl_num_bet = ctk.CTkLabel(bet_config_frame, text="Número a elegir (0-36):", font=ctk.CTkFont(weight="bold"))
        self.num_bet_entry = ctk.CTkEntry(bet_config_frame, placeholder_text="0-36")
        
        # Cantidad a apostar
        ctk.CTkLabel(bet_config_frame, text="Monto a Apostar ($):", font=ctk.CTkFont(weight="bold")).grid(row=2, column=0, padx=10, pady=10, sticky="w")
        self.bet_amount_entry = ctk.CTkEntry(bet_config_frame, placeholder_text="Monto")
        self.bet_amount_entry.insert(0, "50")
        self.bet_amount_entry.grid(row=2, column=1, padx=10, pady=10, sticky="ew")

        # Botón de Girar
        self.btn_spin = ctk.CTkButton(
            left_panel,
            text="¡Girar Ruleta!",
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color="#D90429",
            hover_color="#9B001C",
            height=45,
            command=self.spin_roulette
        )
        self.btn_spin.grid(row=2, column=0, padx=15, pady=15, sticky="ew")

        # Resultado de la ronda
        self.lbl_result = ctk.CTkLabel(
            left_panel,
            text="Elige tu apuesta y gira la ruleta.",
            font=ctk.CTkFont(size=14, slant="italic"),
            justify="center"
        )
        self.lbl_result.grid(row=3, column=0, padx=15, pady=10, sticky="ew")

        # Historial de giros
        history_frame = ctk.CTkFrame(left_panel)
        history_frame.grid(row=5, column=0, padx=15, pady=15, sticky="nsew")
        history_frame.grid_columnconfigure(0, weight=1)
        history_frame.grid_rowconfigure(1, weight=1)

        ctk.CTkLabel(history_frame, text="Historial de Números", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, padx=10, pady=5, sticky="w")
        
        self.history_canvas = ctk.CTkCanvas(history_frame, height=50, bg="#2b2b2b", highlightthickness=0)
        self.history_canvas.grid(row=1, column=0, padx=10, pady=(0, 10), sticky="ew")

        # ---- Panel Derecho: Canvas de la Ruleta ----
        right_panel = ctk.CTkFrame(self.tab_manual)
        right_panel.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        right_panel.grid_columnconfigure(0, weight=1)
        right_panel.grid_rowconfigure(0, weight=1)

        self.canvas_width = 380
        self.canvas_height = 380
        self.roulette_canvas = ctk.CTkCanvas(
            right_panel, 
            width=self.canvas_width, 
            height=self.canvas_height, 
            bg="#212121", 
            highlightthickness=0
        )
        self.roulette_canvas.pack(expand=True, padx=20, pady=20)
        
        # Dibujar ruleta inicial
        self.draw_roulette(0)

    def on_bet_type_change(self, val):
        if val == "Número Específico":
            self.lbl_num_bet.grid(row=1, column=0, padx=10, pady=10, sticky="w")
            self.num_bet_entry.grid(row=1, column=1, padx=10, pady=10, sticky="ew")
        else:
            self.lbl_num_bet.grid_forget()
            self.num_bet_entry.grid_forget()

    def reset_balance(self):
        self.balance = 1000
        self.lbl_balance.configure(text=f"Saldo actual: ${self.balance}")
        self.lbl_result.configure(text="Saldo reiniciado. Elige tu apuesta y gira la ruleta.", text_color="#FFFFFF")

    # =========================================================================
    #                      DIBUJO DE LA RULETA Y ANIMACIÓN
    # =========================================================================
    def draw_roulette(self, rotation):
        self.roulette_canvas.delete("all")
        
        cx = self.canvas_width / 2
        cy = self.canvas_height / 2
        radius = 160
        
        # 1. Dibujar el borde de la ruleta (madera/oro)
        self.roulette_canvas.create_oval(cx - radius - 15, cy - radius - 15, cx + radius + 15, cy + radius + 15, fill="#5C3A21", outline="#8E5E38", width=3)
        self.roulette_canvas.create_oval(cx - radius, cy - radius, cx + radius, cy + radius, fill="#111", outline="#CFB53B", width=2)
        
        # 2. Dibujar cada sector de los 37 números
        num_sectors = 37
        angle_width = 360 / num_sectors
        
        for i, num in enumerate(ROULETTE_NUMBERS):
            # El sector inicial se compensa con el ángulo de rotación actual
            start_angle = i * angle_width + rotation - angle_width/2
            color = get_number_color(num)
            
            fill_color = "#2D6A4F" if color == "green" else ("#D90429" if color == "red" else "#1A1A1A")
            outline_color = "#CFB53B" if color == "green" else "#444"
            
            # Dibujar el arco del sector
            self.roulette_canvas.create_arc(
                cx - radius, cy - radius, cx + radius, cy + radius,
                start=start_angle, extent=angle_width,
                fill=fill_color, outline=outline_color, width=1
            )
            
            # Dibujar el número cerca del borde
            text_angle_rad = math.radians(start_angle + angle_width / 2)
            tx = cx + (radius - 20) * math.cos(text_angle_rad)
            ty = cy - (radius - 20) * math.sin(text_angle_rad) # Coordenada Y invertida en canvas
            
            # Rotar el número para que quede bonito (opcional, aquí simple)
            self.roulette_canvas.create_text(
                tx, ty,
                text=str(num),
                fill="#FFFFFF" if color != "green" else "#CFB53B",
                font=ctk.CTkFont(size=9, weight="bold")
            )
            
        # 3. Centro dorado de la ruleta
        inner_r = 80
        self.roulette_canvas.create_oval(cx - inner_r, cy - inner_r, cx + inner_r, cy + inner_r, fill="#111", outline="#CFB53B", width=2)
        self.roulette_canvas.create_oval(cx - 30, cy - 30, cx + 30, cy + 30, fill="#CFB53B", outline="#8E5E38", width=1)
        
        # 4. Puntero indicador superior fijo (flecha)
        self.roulette_canvas.create_polygon(
            cx - 10, cy - radius - 12,
            cx + 10, cy - radius - 12,
            cx, cy - radius + 5,
            fill="#CFB53B", outline="#8E5E38"
        )
        self.roulette_canvas.create_oval(cx - 5, cy - radius - 20, cx + 5, cy - radius - 10, fill="#FFFFFF") # Bola estática arriba para simular la bola cuando se detiene

    def animate_spin(self):
        if not self.is_spinning:
            return
            
        # Añadir ángulo
        self.spin_angle += self.spin_speed
        self.spin_angle %= 360
        
        # Desaceleración
        self.spin_speed *= 0.965
        
        # Redibujar ruleta
        self.draw_roulette(self.spin_angle)
        
        # Si la velocidad es muy baja, detener
        if self.spin_speed < 0.2:
            self.is_spinning = False
            self.btn_spin.configure(state="normal")
            
            # Forzar el ángulo final para que coincida exactamente con la bola arriba
            idx = ROULETTE_NUMBERS.index(self.winning_number)
            # El puntero está arriba (90 grados en la convención de create_arc de Tkinter, que mide antihorario desde la derecha,
            # lo que equivale a 90 grados).
            # Para que el sector `idx` quede exactamente a 90 grados, el ángulo de rotación de la ruleta debe cumplir:
            # 90 = idx * (360/37) + final_rotation  => final_rotation = 90 - idx * (360/37)
            angle_width = 360 / 37
            final_rotation = 90 - (idx * angle_width)
            self.draw_roulette(final_rotation)
            
            self.evaluate_manual_result()
        else:
            # Siguiente frame de la animación
            self.after(20, self.animate_spin)

    def spin_roulette(self):
        if self.is_spinning:
            return
            
        # Validar apuesta
        try:
            bet_amount = int(self.bet_amount_entry.get())
        except ValueError:
            self.lbl_result.configure(text="Error: El monto de apuesta debe ser un número entero.", text_color="#D90429")
            return

        if bet_amount <= 0:
            self.lbl_result.configure(text="Error: La apuesta debe ser mayor a 0.", text_color="#D90429")
            return
            
        if bet_amount > self.balance:
            self.lbl_result.configure(text="Error: No tienes suficiente saldo.", text_color="#D90429")
            return

        bet_type = self.bet_type_menu.get()
        if bet_type == "Número Específico":
            try:
                specific_num = int(self.num_bet_entry.get())
                if specific_num < 0 or specific_num > 36:
                    raise ValueError
            except ValueError:
                self.lbl_result.configure(text="Error: Introduce un número válido entre 0 y 36.", text_color="#D90429")
                return

        # Restar apuesta
        self.balance -= bet_amount
        self.lbl_balance.configure(text=f"Saldo actual: ${self.balance}")
        
        # Determinar número ganador de antemano de forma aleatoria
        self.winning_number = random.choice(ROULETTE_NUMBERS)
        
        # Configurar animación
        self.is_spinning = True
        self.btn_spin.configure(state="disabled")
        self.spin_speed = random.uniform(30, 45) # Velocidad inicial aleatoria
        self.lbl_result.configure(text="Girando la ruleta...", text_color="#FFFFFF")
        
        # Iniciar animación
        self.animate_spin()

    def evaluate_manual_result(self):
        bet_amount = int(self.bet_amount_entry.get())
        bet_type = self.bet_type_menu.get()
        num = self.winning_number
        color = get_number_color(num)
        
        # Determinar si ganó
        won = False
        payout_multiplier = 0
        
        if bet_type == "Rojo":
            won = (color == "red")
            payout_multiplier = 2
        elif bet_type == "Negro":
            won = (color == "black")
            payout_multiplier = 2
        elif bet_type == "Par":
            won = (num != 0 and num % 2 == 0)
            payout_multiplier = 2
        elif bet_type == "Impar":
            won = (num != 0 and num % 2 != 0)
            payout_multiplier = 2
        elif bet_type == "Falta (1-18)":
            won = (1 <= num <= 18)
            payout_multiplier = 2
        elif bet_type == "Pasa (19-36)":
            won = (19 <= num <= 36)
            payout_multiplier = 2
        elif bet_type == "Número Específico":
            specific_num = int(self.num_bet_entry.get())
            won = (num == specific_num)
            payout_multiplier = 36

        # Pagar premio
        earnings = 0
        if won:
            earnings = bet_amount * payout_multiplier
            self.balance += earnings
            self.lbl_balance.configure(text=f"Saldo actual: ${self.balance}")
            
            color_text = "Rojo" if color == "red" else ("Negro" if color == "black" else "Verde")
            res_str = f"¡GANASTE! Salió el {num} ({color_text}).\nGanancia: +${earnings} (Neto: +${earnings - bet_amount})"
            self.lbl_result.configure(text=res_str, text_color="#2D6A4F")
        else:
            color_text = "Rojo" if color == "red" else ("Negro" if color == "black" else "Verde")
            res_str = f"Perdiste. Salió el {num} ({color_text}).\nPérdida: -${bet_amount}"
            self.lbl_result.configure(text=res_str, text_color="#D90429")

        # Agregar al historial
        self.history.append((num, color))
        if len(self.history) > 10:
            self.history.pop(0)
            
        self.update_history_display()

    def update_history_display(self):
        self.history_canvas.delete("all")
        
        # Dibujar burbujas de colores con los números del historial
        x_offset = 20
        radius = 16
        
        for num, color in self.history:
            fill_color = "#2D6A4F" if color == "green" else ("#D90429" if color == "red" else "#1A1A1A")
            
            # Dibujar círculo
            self.history_canvas.create_oval(
                x_offset - radius, 25 - radius,
                x_offset + radius, 25 + radius,
                fill=fill_color, outline="#CFB53B" if color == "green" else "#555", width=1.5
            )
            
            # Dibujar número
            self.history_canvas.create_text(
                x_offset, 25,
                text=str(num),
                fill="#FFFFFF",
                font=ctk.CTkFont(size=11, weight="bold")
            )
            
            x_offset += 40

    # =========================================================================
    #                    PANELES Y ESTRUCTURA: MONTE CARLO
    # =========================================================================
    def setup_montecarlo_tab(self):
        self.tab_montecarlo.grid_columnconfigure(0, weight=1)
        self.tab_montecarlo.grid_columnconfigure(1, weight=2) # Más espacio para el gráfico
        self.tab_montecarlo.grid_rowconfigure(0, weight=1)

        # ---- Panel Izquierdo: Controles de Simulación ----
        control_panel = ctk.CTkScrollableFrame(self.tab_montecarlo)
        control_panel.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        control_panel.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(control_panel, text="Parámetros de Monte Carlo", font=ctk.CTkFont(size=16, weight="bold")).grid(row=0, column=0, padx=10, pady=(10, 15), sticky="w")

        # Saldo Inicial
        ctk.CTkLabel(control_panel, text="Saldo Inicial ($):", font=ctk.CTkFont(weight="bold")).grid(row=1, column=0, padx=10, pady=5, sticky="w")
        self.mc_initial_balance = ctk.CTkEntry(control_panel)
        self.mc_initial_balance.insert(0, "1000")
        self.mc_initial_balance.grid(row=2, column=0, padx=10, pady=(0, 10), sticky="ew")

        # Número de Giros
        ctk.CTkLabel(control_panel, text="Número de Giros a Simular:", font=ctk.CTkFont(weight="bold")).grid(row=3, column=0, padx=10, pady=5, sticky="w")
        self.mc_spins = ctk.CTkEntry(control_panel)
        self.mc_spins.insert(0, "1000")
        self.mc_spins.grid(row=4, column=0, padx=10, pady=(0, 10), sticky="ew")

        # Apuesta Base
        ctk.CTkLabel(control_panel, text="Apuesta Base ($):", font=ctk.CTkFont(weight="bold")).grid(row=5, column=0, padx=10, pady=5, sticky="w")
        self.mc_base_bet = ctk.CTkEntry(control_panel)
        self.mc_base_bet.insert(0, "10")
        self.mc_base_bet.grid(row=6, column=0, padx=10, pady=(0, 10), sticky="ew")

        # Estrategia de Apuesta
        ctk.CTkLabel(control_panel, text="Estrategia de Apuesta:", font=ctk.CTkFont(weight="bold")).grid(row=7, column=0, padx=10, pady=5, sticky="w")
        self.mc_strategy = ctk.CTkOptionMenu(
            control_panel,
            values=[
                "Apuesta Fija (Rojo)", 
                "Martingala (Rojo)", 
                "D'Alembert (Rojo)", 
                "Fibonacci (Rojo)"
            ]
        )
        self.mc_strategy.grid(row=8, column=0, padx=10, pady=(0, 15), sticky="ew")

        # Botón de simulación
        self.btn_run_sim = ctk.CTkButton(
            control_panel,
            text="Ejecutar Simulación",
            font=ctk.CTkFont(size=15, weight="bold"),
            fg_color="#2D6A4F",
            hover_color="#1B4332",
            height=40,
            command=self.run_montecarlo_simulation
        )
        self.btn_run_sim.grid(row=9, column=0, padx=10, pady=15, sticky="ew")

        # Reporte de resultados
        self.report_frame = ctk.CTkFrame(control_panel)
        self.report_frame.grid(row=10, column=0, padx=10, pady=10, sticky="ew")
        self.report_frame.grid_columnconfigure(0, weight=1)
        
        self.lbl_report = ctk.CTkLabel(
            self.report_frame,
            text="Resultados de la simulación aparecerán aquí.",
            font=ctk.CTkFont(size=12),
            justify="left"
        )
        self.lbl_report.grid(row=0, column=0, padx=15, pady=15, sticky="w")

        # ---- Panel Derecho: Gráfico de Evolución del Saldo ----
        self.chart_panel = ctk.CTkFrame(self.tab_montecarlo)
        self.chart_panel.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        self.chart_panel.grid_columnconfigure(0, weight=1)
        self.chart_panel.grid_rowconfigure(0, weight=1)

        self.fig, self.ax = plt.subplots(figsize=(6, 4), dpi=100)
        self.fig.patch.set_facecolor('#2b2b2b')
        self.ax.set_facecolor('#1a1a1a')
        self.ax.spines['bottom'].set_color('#888888')
        self.ax.spines['top'].set_color('#888888')
        self.ax.spines['left'].set_color('#888888')
        self.ax.spines['right'].set_color('#888888')
        self.ax.tick_params(colors='#ffffff', which='both')
        self.ax.xaxis.label.set_color('#ffffff')
        self.ax.yaxis.label.set_color('#ffffff')
        self.ax.set_title("Evolución del Saldo", color='#ffffff', fontsize=12, fontweight='bold')
        self.ax.set_xlabel("Giros")
        self.ax.set_ylabel("Saldo ($)")
        self.ax.grid(True, color="#333333", linestyle="--")

        self.chart_canvas = FigureCanvasTkAgg(self.fig, master=self.chart_panel)
        self.chart_canvas.get_tk_widget().pack(fill="both", expand=True, padx=10, pady=10)

    # =========================================================================
    #                   LÓGICA DE SIMULACIÓN DE MONTE CARLO
    # =========================================================================
    def run_montecarlo_simulation(self):
        # 1. Validar parámetros
        try:
            initial_balance = float(self.mc_initial_balance.get())
            spins = int(self.mc_spins.get())
            base_bet = float(self.mc_base_bet.get())
        except ValueError:
            self.lbl_report.configure(text="Error: Por favor introduce valores válidos.")
            return

        if initial_balance <= 0 or spins <= 0 or base_bet <= 0:
            self.lbl_report.configure(text="Error: Todos los parámetros deben ser mayores a cero.")
            return

        strategy = self.mc_strategy.get()
        
        # 2. Inicializar variables de simulación
        current_balance = initial_balance
        history_balances = [current_balance]
        wins = 0
        losses = 0
        bankruptcy_spin = -1
        
        # Variables específicas de estrategias
        current_bet = base_bet
        
        # Para Fibonacci
        fib_seq = [1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233, 377, 610, 987, 1597]
        fib_idx = 0

        # Simular giros
        for i in range(1, spins + 1):
            if current_balance < current_bet:
                # Intenta apostar todo lo que le queda
                current_bet = current_balance
                if current_bet <= 0:
                    bankruptcy_spin = i - 1
                    break

            # Lanzar bola en ruleta europea
            spin_num = random.choice(ROULETTE_NUMBERS)
            color = get_number_color(spin_num)
            
            # Determinar si ganamos (apostando al Rojo)
            won = (color == "red")
            
            if won:
                current_balance += current_bet  # Ganancia neta es 1x la apuesta en rojo/negro
                wins += 1
                
                # Aplicar lógica de la estrategia ante victoria
                if strategy == "Martingala (Rojo)":
                    current_bet = base_bet
                elif strategy == "D'Alembert (Rojo)":
                    current_bet = max(base_bet, current_bet - base_bet)
                elif strategy == "Fibonacci (Rojo)":
                    fib_idx = max(0, fib_idx - 2)
                    current_bet = base_bet * fib_seq[min(fib_idx, len(fib_seq)-1)]
            else:
                current_balance -= current_bet
                losses += 1
                
                # Aplicar lógica de la estrategia ante derrota
                if strategy == "Martingala (Rojo)":
                    current_bet *= 2
                elif strategy == "D'Alembert (Rojo)":
                    current_bet += base_bet
                elif strategy == "Fibonacci (Rojo)":
                    fib_idx += 1
                    current_bet = base_bet * fib_seq[min(fib_idx, len(fib_seq)-1)]

            history_balances.append(current_balance)

            # Control de quiebra total
            if current_balance <= 0:
                bankruptcy_spin = i
                break

        # 3. Actualizar gráfico
        self.ax.clear()
        self.ax.set_facecolor('#1a1a1a')
        self.ax.grid(True, color="#333333", linestyle="--")
        self.ax.set_title(f"Evolución de Saldo - {strategy}", color='#ffffff', fontsize=12, fontweight='bold')
        self.ax.set_xlabel("Giros")
        self.ax.set_ylabel("Saldo ($)")
        
        steps = np.arange(len(history_balances))
        
        # Color del trazo según resultado final
        line_color = "#2D6A4F" if current_balance >= initial_balance else "#D90429"
        self.ax.plot(steps, history_balances, color=line_color, linewidth=1.5)
        
        # Línea de referencia del saldo inicial
        self.ax.axhline(y=initial_balance, color="#CFB53B", linestyle=":", label="Saldo Inicial")
        
        self.ax.legend(facecolor='#2b2b2b', labelcolor='#ffffff')
        self.fig.tight_layout()
        self.chart_canvas.draw()

        # 4. Generar reporte
        total_spins = len(history_balances) - 1
        win_rate = (wins / total_spins * 100) if total_spins > 0 else 0
        roi = ((current_balance - initial_balance) / initial_balance * 100)
        
        status_text = "ACTIVO" if bankruptcy_spin == -1 else f"QUIEBRA (Giro {bankruptcy_spin})"
        
        report = (
            f"• Estrategia: {strategy}\n"
            f"• Giros Jugados: {total_spins} de {spins}\n"
            f"• Estado Final: {status_text}\n"
            f"• Victorias (Rojo): {wins} ({win_rate:.2f}%)\n"
            f"• Derrotas: {losses} ({100 - win_rate:.2f}%)\n"
            f"• Saldo Final: ${current_balance:.2f}\n"
            f"• Máximo Saldo: ${max(history_balances):.2f}\n"
            f"• Mínimo Saldo: ${min(history_balances):.2f}\n"
            f"• Retorno (ROI): {roi:+.2f}%\n\n"
            f"Nota: La probabilidad teórica del Rojo es 48.65%.\n"
            f"La ventaja de la casa es del 2.70% (debido al 0)."
        )
        self.lbl_report.configure(text=report)

    # Requerido por la app
    def on_show(self):
        pass
