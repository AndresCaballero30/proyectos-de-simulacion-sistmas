import tkinter as tk
from tkinter import ttk, messagebox
import customtkinter as ctk
import numpy as np
import matplotlib
matplotlib.use("TkAgg")
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from simulation.generators import mid_squares, linear_congruential, multiplicative_congruential

class GeneratorFrame(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.generated_data = []  
        self.generated_ri_only = [] 

        # Configurar grid de 2 filas: Título y Cuerpo principal
        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # ------------------ 1. ENCABEZADO ------------------
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 0))
        
        title_label = ctk.CTkLabel(
            header_frame, 
            text="Generador de Números Pseudoaleatorios (ri)", 
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title_label.pack(side="left", padx=10, pady=5)

        # ------------------ 2. PANEL PRINCIPAL ------------------
        # Dividido en panel izquierdo (Entradas y Controles) y panel derecho (Resultados y Gráficos)
        main_content = ctk.CTkFrame(self, fg_color="transparent")
        main_content.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        
        main_content.grid_rowconfigure(0, weight=1)
        main_content.grid_columnconfigure(0, weight=3) # Entradas y tabla (más ancho)
        main_content.grid_columnconfigure(1, weight=2) # Gráficos (más angosto)

        # ----- 2.1 PANEL IZQUIERDO (PARÁMETROS Y TABLA) -----
        left_panel = ctk.CTkFrame(main_content)
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 5), pady=0)
        left_panel.grid_rowconfigure(1, weight=1) # Fila de la tabla es la que se estira
        left_panel.grid_columnconfigure(0, weight=1)

        # 2.1.1 Configuración de Parámetros (Inputs)
        inputs_frame = ctk.CTkFrame(left_panel, fg_color="transparent")
        inputs_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        
        # Selector de Método
        ctk.CTkLabel(inputs_frame, text="Método:", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.method_var = ctk.StringVar(value="Cuadrados Medios")
        self.method_menu = ctk.CTkOptionMenu(
            inputs_frame,
            values=["Cuadrados Medios", "Congruencial Lineal", "Congruencial Multiplicativo"],
            variable=self.method_var,
            command=self.on_method_change,
            width=180
        )
        self.method_menu.grid(row=0, column=1, padx=5, pady=5, sticky="w")

        # Contenedor dinámico para las entradas según el método
        self.params_frame = ctk.CTkFrame(inputs_frame, fg_color="transparent")
        self.params_frame.grid(row=1, column=0, columnspan=2, pady=5, sticky="ew")
        
        # Diccionario para almacenar las referencias a los widgets de entrada
        self.entries = {}
        self.draw_inputs() # Dibuja inputs iniciales (Cuadrados Medios)

        # Botón Generar
        self.btn_generate = ctk.CTkButton(
            inputs_frame, 
            text="Generar", 
            command=self.generate_numbers,
            fg_color="#2A9D8F",
            hover_color="#264653",
            font=ctk.CTkFont(weight="bold")
        )
        self.btn_generate.grid(row=0, column=2, rowspan=2, padx=15, pady=5, sticky="ns")

        # 2.1.2 Tabla para mostrar Resultados
        table_container = ctk.CTkFrame(left_panel)
        table_container.grid(row=1, column=0, sticky="nsew", padx=10, pady=(5, 10))
        table_container.grid_rowconfigure(0, weight=1)
        table_container.grid_columnconfigure(0, weight=1)

        # Estilizar el Treeview de Tkinter para que se acople con CustomTkinter
        style = ttk.Style()
        style.theme_use("default")
        
        # Colores para el Treeview (Modo oscuro por defecto)
        style.configure(
            "Custom.Treeview",
            background="#2b2b2b",
            foreground="white",
            rowheight=25,
            fieldbackground="#2b2b2b",
            bordercolor="#3f3f3f",
            borderwidth=0
        )
        style.map("Custom.Treeview", background=[("selected", "#1F6AA5")])
        style.configure(
            "Custom.Treeview.Heading",
            background="#1f1f1f",
            foreground="white",
            relief="flat",
            font=ctk.CTkFont(weight="bold")
        )
        style.map("Custom.Treeview.Heading", background=[("active", "#2d2d2d")])

        # Crear el widget Treeview
        self.tree = ttk.Treeview(table_container, style="Custom.Treeview", show="headings")
        self.tree.grid(row=0, column=0, sticky="nsew")

        # Barras de desplazamiento
        vsb = ttk.Scrollbar(table_container, orient="vertical", command=self.tree.yview)
        vsb.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=vsb.set)

        # Acciones inferiores en panel izquierdo
        actions_frame = ctk.CTkFrame(left_panel, fg_color="transparent")
        actions_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=(0, 10))

        self.btn_copy = ctk.CTkButton(
            actions_frame, 
            text="Copiar al Portapapeles", 
            command=self.copy_to_clipboard,
            state="disabled",
            width=150
        )
        self.btn_copy.pack(side="left", padx=5)

        self.btn_export = ctk.CTkButton(
            actions_frame, 
            text="Exportar TXT", 
            command=self.export_to_txt,
            state="disabled",
            width=100
        )
        self.btn_export.pack(side="left", padx=5)

        self.btn_send_tests = ctk.CTkButton(
            actions_frame, 
            text="Enviar a Pruebas ➡️", 
            command=self.send_to_tests,
            state="disabled",
            fg_color="#E76F51",
            hover_color="#D90429",
            font=ctk.CTkFont(weight="bold")
        )
        self.btn_send_tests.pack(side="right", padx=5)

        # ----- 2.2 PANEL DERECHO (VISUALIZACIÓN DE GRÁFICOS) -----
        right_panel = ctk.CTkFrame(main_content)
        right_panel.grid(row=0, column=1, sticky="nsew", padx=(5, 0), pady=0)
        right_panel.grid_rowconfigure(0, weight=1)
        right_panel.grid_columnconfigure(0, weight=1)

        # Crear Tabview para separar el Gráfico de Dispersión del Histograma
        self.tabs = ctk.CTkTabview(right_panel)
        self.tabs.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        self.tabs.add("Gráfico de Dispersión")
        self.tabs.add("Histograma")

        # Contenedores para figuras de matplotlib
        self.scatter_tab = self.tabs.tab("Gráfico de Dispersión")
        self.hist_tab = self.tabs.tab("Histograma")
        
        self.scatter_tab.grid_rowconfigure(0, weight=1)
        self.scatter_tab.grid_columnconfigure(0, weight=1)
        self.hist_tab.grid_rowconfigure(0, weight=1)
        self.hist_tab.grid_columnconfigure(0, weight=1)

        # Crear figuras vacías inicialmente
        self.init_plots()

    def on_show(self):
        # Asegurar de actualizar colores del Treeview por si cambió el tema visual de la app
        bg = "#2b2b2b" if ctk.get_appearance_mode() == "Dark" else "#f0f0f0"
        fg = "white" if ctk.get_appearance_mode() == "Dark" else "black"
        head_bg = "#1f1f1f" if ctk.get_appearance_mode() == "Dark" else "#ebebeb"
        head_fg = "white" if ctk.get_appearance_mode() == "Dark" else "black"
        
        style = ttk.Style()
        style.configure("Custom.Treeview", background=bg, foreground=fg, fieldbackground=bg)
        style.configure("Custom.Treeview.Heading", background=head_bg, foreground=head_fg)

    def on_method_change(self, value):
        self.draw_inputs()

    def draw_inputs(self):
        # Limpiar inputs anteriores
        for widget in self.params_frame.winfo_children():
            widget.destroy()
        self.entries = {}

        method = self.method_var.get()
        
        if method == "Cuadrados Medios":
            # Semilla X0
            ctk.CTkLabel(self.params_frame, text="Semilla (X0):").grid(row=0, column=0, padx=5, pady=5, sticky="e")
            ent_seed = ctk.CTkEntry(self.params_frame, width=90, placeholder_text="ej: 3708")
            ent_seed.insert(0, "3708")
            ent_seed.grid(row=0, column=1, padx=5, pady=5, sticky="w")
            self.entries["seed"] = ent_seed

            # N
            ctk.CTkLabel(self.params_frame, text="Cantidad (N):").grid(row=0, column=2, padx=5, pady=5, sticky="e")
            ent_n = ctk.CTkEntry(self.params_frame, width=90, placeholder_text="ej: 100")
            ent_n.insert(0, "100")
            ent_n.grid(row=0, column=3, padx=5, pady=5, sticky="w")
            self.entries["n"] = ent_n

        elif method in ["Congruencial Lineal", "Congruencial Multiplicativo"]:
            # Semilla X0
            ctk.CTkLabel(self.params_frame, text="Semilla (X0):").grid(row=0, column=0, padx=5, pady=5, sticky="e")
            ent_seed = ctk.CTkEntry(self.params_frame, width=70)
            ent_seed.insert(0, "4")
            ent_seed.grid(row=0, column=1, padx=5, pady=5, sticky="w")
            self.entries["seed"] = ent_seed

            # Multiplicador a
            ctk.CTkLabel(self.params_frame, text="Mult. (a):").grid(row=0, column=2, padx=5, pady=5, sticky="e")
            ent_a = ctk.CTkEntry(self.params_frame, width=70)
            ent_a.insert(0, "5")
            ent_a.grid(row=0, column=3, padx=5, pady=5, sticky="w")
            self.entries["a"] = ent_a

            if method == "Congruencial Lineal":
                # Constante c
                ctk.CTkLabel(self.params_frame, text="C. Adit. (c):").grid(row=1, column=0, padx=5, pady=5, sticky="e")
                ent_c = ctk.CTkEntry(self.params_frame, width=70)
                ent_c.insert(0, "7")
                ent_c.grid(row=1, column=1, padx=5, pady=5, sticky="w")
                self.entries["c"] = ent_c
            
            # Modulo m
            ctk.CTkLabel(self.params_frame, text="Módulo (m):").grid(row=1, column=2, padx=5, pady=5, sticky="e")
            ent_m = ctk.CTkEntry(self.params_frame, width=70)
            ent_m.insert(0, "32")
            ent_m.grid(row=1, column=3, padx=5, pady=5, sticky="w")
            self.entries["m"] = ent_m

            # N
            ctk.CTkLabel(self.params_frame, text="Cantidad (N):").grid(row=0, column=4, padx=5, pady=5, sticky="e")
            ent_n = ctk.CTkEntry(self.params_frame, width=70)
            ent_n.insert(0, "30")
            ent_n.grid(row=0, column=5, padx=5, pady=5, sticky="w")
            self.entries["n"] = ent_n

    def init_plots(self):
        # Crear figuras vacías iniciales para dispersión
        self.fig_scatter = Figure(figsize=(4, 3.5), dpi=100, facecolor='#2b2b2b')
        self.ax_scatter = self.fig_scatter.add_subplot(111)
        self.ax_scatter.set_title("Grafico Ri vs Ri+1 (Independencia)", color="white", fontsize=10)
        self.ax_scatter.tick_params(colors="white")
        self.ax_scatter.set_facecolor("#1e1e1e")
        self.ax_scatter.spines['bottom'].set_color('white')
        self.ax_scatter.spines['left'].set_color('white')
        self.ax_scatter.spines['top'].set_color('none')
        self.ax_scatter.spines['right'].set_color('none')
        self.canvas_scatter = FigureCanvasTkAgg(self.fig_scatter, master=self.scatter_tab)
        self.canvas_scatter.get_widget_cube = self.canvas_scatter.get_tk_widget().grid(row=0, column=0, sticky="nsew")

        # Figuras vacías para histograma
        self.fig_hist = Figure(figsize=(4, 3.5), dpi=100, facecolor='#2b2b2b')
        self.ax_hist = self.fig_hist.add_subplot(111)
        self.ax_hist.set_title("Histograma de Frecuencias (Uniformidad)", color="white", fontsize=10)
        self.ax_hist.tick_params(colors="white")
        self.ax_hist.set_facecolor("#1e1e1e")
        self.ax_hist.spines['bottom'].set_color('white')
        self.ax_hist.spines['left'].set_color('white')
        self.ax_hist.spines['top'].set_color('none')
        self.ax_hist.spines['right'].set_color('none')
        self.canvas_hist = FigureCanvasTkAgg(self.fig_hist, master=self.hist_tab)
        self.canvas_hist.get_widget_cube = self.canvas_hist.get_tk_widget().grid(row=0, column=0, sticky="nsew")

    def update_plots(self):
        # Limpiar y redibujar dispersión
        self.ax_scatter.clear()
        self.ax_scatter.set_facecolor("#1e1e1e" if ctk.get_appearance_mode() == "Dark" else "#f7f7f7")
        self.fig_scatter.set_facecolor("#2b2b2b" if ctk.get_appearance_mode() == "Dark" else "#ebebeb")
        text_color = "white" if ctk.get_appearance_mode() == "Dark" else "black"
        self.ax_scatter.tick_params(colors=text_color)
        self.ax_scatter.spines['bottom'].set_color(text_color)
        self.ax_scatter.spines['left'].set_color(text_color)

        # Limpiar y redibujar histograma
        self.ax_hist.clear()
        self.ax_hist.set_facecolor("#1e1e1e" if ctk.get_appearance_mode() == "Dark" else "#f7f7f7")
        self.fig_hist.set_facecolor("#2b2b2b" if ctk.get_appearance_mode() == "Dark" else "#ebebeb")
        self.ax_hist.tick_params(colors=text_color)
        self.ax_hist.spines['bottom'].set_color(text_color)
        self.ax_hist.spines['left'].set_color(text_color)

        if len(self.generated_ri_only) > 1:
            # Gráfico de Dispersión (ri vs ri+1)
            x_data = self.generated_ri_only[:-1]
            y_data = self.generated_ri_only[1:]
            
            self.ax_scatter.scatter(x_data, y_data, color="#2A9D8F", alpha=0.7, edgecolors="none")
            self.ax_scatter.set_title("Gráfico Ri vs Ri+1 (Independencia)", color=text_color, fontsize=10)
            self.ax_scatter.set_xlabel("Ri", color=text_color, fontsize=8)
            self.ax_scatter.set_ylabel("Ri+1", color=text_color, fontsize=8)
            self.ax_scatter.set_xlim(0, 1)
            self.ax_scatter.set_ylim(0, 1)

            # Histograma
            num_bins = max(5, int(np.sqrt(len(self.generated_ri_only))))
            self.ax_hist.hist(self.generated_ri_only, bins=num_bins, color="#E76F51", edgecolor="#264653", alpha=0.8, density=False)
            self.ax_hist.set_title("Histograma de Frecuencias (Uniformidad)", color=text_color, fontsize=10)
            self.ax_hist.set_xlabel("Rango [0, 1)", color=text_color, fontsize=8)
            self.ax_hist.set_ylabel("Frecuencia", color=text_color, fontsize=8)
            self.ax_hist.set_xlim(0, 1)
            
            # Dibujar línea horizontal de frecuencia esperada
            expected_freq = len(self.generated_ri_only) / num_bins
            self.ax_hist.axhline(expected_freq, color="red", linestyle="dashed", linewidth=1.5, label=f"Esp: {expected_freq:.1f}")
            self.ax_hist.legend(loc="upper right", fontsize=8)
        else:
            self.ax_scatter.set_title("Gráfico Ri vs Ri+1 (Independencia)", color=text_color, fontsize=10)
            self.ax_hist.set_title("Histograma de Frecuencias (Uniformidad)", color=text_color, fontsize=10)

        self.canvas_scatter.draw()
        self.canvas_hist.draw()

    def generate_numbers(self):
        method = self.method_var.get()
        try:
            # Validaciones generales y parseo de entradas
            n = int(self.entries["n"].get())
            if n <= 0:
                raise ValueError("N debe ser un entero positivo.")
            if n > 5000:
                # Límite por rendimiento en la tabla
                resp = messagebox.askyesno("Confirmar", "Generar más de 5000 números puede ralentizar la visualización de la tabla. ¿Desea continuar?")
                if not resp:
                    return

            seed_str = self.entries["seed"].get()
            if not seed_str.isdigit():
                raise ValueError("La semilla (X0) debe ser un número entero.")
            seed = int(seed_str)

            if method == "Cuadrados Medios":
                self.generated_data = mid_squares(seed, n)
            elif method == "Congruencial Lineal":
                a = int(self.entries["a"].get())
                c = int(self.entries["c"].get())
                m = int(self.entries["m"].get())
                self.generated_data = linear_congruential(seed, a, c, m, n)
            elif method == "Congruencial Multiplicativo":
                a = int(self.entries["a"].get())
                m = int(self.entries["m"].get())
                self.generated_data = multiplicative_congruential(seed, a, m, n)

            # Extraer solo los números pseudoaleatorios r_i
            self.generated_ri_only = [item["ri"] for item in self.generated_data]
            
            # Guardar en estado global
            self.controller.shared_data["generated_numbers"] = self.generated_ri_only

            # Cargar tabla
            self.fill_table()

            # Habilitar botones de acción
            self.btn_copy.configure(state="normal")
            self.btn_export.configure(state="normal")
            self.btn_send_tests.configure(state="normal")

            # Actualizar gráficos
            self.update_plots()

        except Exception as e:
            messagebox.showerror("Error de Entrada", f"Datos incorrectos: {str(e)}")

    def fill_table(self):
        # Limpiar filas existentes
        for item in self.tree.get_children():
            self.tree.delete(item)

        method = self.method_var.get()
        
        # Redefinir columnas e inicializar encabezados según el método
        if method == "Cuadrados Medios":
            self.tree["columns"] = ("i", "xi", "xi2", "centro", "ri")
            self.tree.column("i", width=50, anchor="center")
            self.tree.column("xi", width=120, anchor="center")
            self.tree.column("xi2", width=180, anchor="center")
            self.tree.column("centro", width=120, anchor="center")
            self.tree.column("ri", width=120, anchor="center")

            self.tree.heading("i", text="i")
            self.tree.heading("xi", text="Xi")
            self.tree.heading("xi2", text="Xi^2")
            self.tree.heading("centro", text="Extracción Centro")
            self.tree.heading("ri", text="ri")

            for row in self.generated_data:
                self.tree.insert(
                    "", 
                    "end", 
                    values=(
                        row["index"], 
                        row["xi"], 
                        row["xi_squared_str"], 
                        row["center"], 
                        f"{row['ri']:.5f}"
                    )
                )

        elif method in ["Congruencial Lineal", "Congruencial Multiplicativo"]:
            self.tree["columns"] = ("i", "xi", "operacion", "xi_next", "ri")
            self.tree.column("i", width=50, anchor="center")
            self.tree.column("xi", width=100, anchor="center")
            self.tree.column("operacion", width=220, anchor="center")
            self.tree.column("xi_next", width=100, anchor="center")
            self.tree.column("ri", width=120, anchor="center")

            self.tree.heading("i", text="i")
            self.tree.heading("xi", text="Xi")
            self.tree.heading("operacion", text="Operación Modulo")
            self.tree.heading("xi_next", text="Xi+1")
            self.tree.heading("ri", text="ri")

            for row in self.generated_data:
                self.tree.insert(
                    "", 
                    "end", 
                    values=(
                        row["index"], 
                        row["xi"], 
                        row["operation"], 
                        row["xi_next"], 
                        f"{row['ri']:.5f}"
                    )
                )

    def copy_to_clipboard(self):
        if not self.generated_ri_only:
            return
        
        # Copiar separados por coma
        numbers_str = ", ".join([f"{num:.5f}" for num in self.generated_ri_only])
        self.clipboard_clear()
        self.clipboard_append(numbers_str)
        messagebox.showinfo("Éxito", f"Se han copiado {len(self.generated_ri_only)} números al portapapeles.")

    def export_to_txt(self):
        if not self.generated_ri_only:
            return
            
        file_path = tk.filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Archivos de Texto", "*.txt"), ("Todos los archivos", "*.*")],
            title="Guardar Números Pseudoaleatorios"
        )
        
        if file_path:
            try:
                with open(file_path, "w") as f:
                    for num in self.generated_ri_only:
                        f.write(f"{num:.6f}\n")
                messagebox.showinfo("Éxito", f"Números exportados correctamente en {file_path}")
            except Exception as e:
                messagebox.showerror("Error al guardar", f"No se pudo guardar el archivo: {str(e)}")

    def send_to_tests(self):
        if not self.generated_ri_only:
            return
        # Ir a la ventana de pruebas
        self.controller.show_test_frame()
