import tkinter as tk
from tkinter import ttk, messagebox
import customtkinter as ctk
import numpy as np

from simulation.statistical_tests import mean_test, variance_test, chi_squared_test, kolmogorov_smirnov_test

class TestFrame(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        # Configuración grid principal de 2 filas: Título y Cuerpo
        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # ------------------ 1. ENCABEZADO ------------------
        header_frame = ctk.CTkFrame(self, fg_color="transparent")
        header_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 0))
        
        title_label = ctk.CTkLabel(
            header_frame, 
            text="Pruebas Estadísticas de Aleatoriedad", 
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title_label.pack(side="left", padx=10, pady=5)

        # ------------------ 2. PANEL PRINCIPAL ------------------
        # Dividido en panel izquierdo (Carga y Selección) y panel derecho (Resultados detallados)
        main_content = ctk.CTkFrame(self, fg_color="transparent")
        main_content.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)
        
        main_content.grid_rowconfigure(0, weight=1)
        main_content.grid_columnconfigure(0, weight=3) # Panel de carga (Más ancho para TextBox de datos)
        main_content.grid_columnconfigure(1, weight=4) # Panel de Resultados (Más ancho para tablas estadísticas)

        # ----- 2.1 PANEL IZQUIERDO: CARGA DE DATOS Y PRUEBAS -----
        left_panel = ctk.CTkFrame(main_content)
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 5), pady=0)
        left_panel.grid_rowconfigure(2, weight=1) # El text box es el que se estira
        left_panel.grid_columnconfigure(0, weight=1)

        # 2.1.1 Configuración de la Prueba
        config_frame = ctk.CTkFrame(left_panel, fg_color="transparent")
        config_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10)

        # Selección de Prueba
        ctk.CTkLabel(config_frame, text="Prueba:", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.test_var = ctk.StringVar(value="Prueba de Medias")
        self.test_menu = ctk.CTkOptionMenu(
            config_frame,
            values=["Prueba de Medias", "Prueba de Varianza", "Prueba Chi-cuadrada", "Prueba Kolmogorov-Smirnov (KS)"],
            variable=self.test_var,
            command=self.on_test_change,
            width=180
        )
        self.test_menu.grid(row=0, column=1, padx=5, pady=5, sticky="w")

        # Nivel de significancia Alpha
        ctk.CTkLabel(config_frame, text="Significancia (α):", font=ctk.CTkFont(weight="bold")).grid(row=0, column=2, padx=5, pady=5, sticky="w")
        self.alpha_var = ctk.StringVar(value="0.05")
        self.alpha_menu = ctk.CTkOptionMenu(
            config_frame,
            values=["0.01", "0.05", "0.10"],
            variable=self.alpha_var,
            width=80
        )
        self.alpha_menu.grid(row=0, column=3, padx=5, pady=5, sticky="w")

        # Campo extra dinámico (ej: número de intervalos para Chi-Cuadrada)
        self.extra_param_frame = ctk.CTkFrame(config_frame, fg_color="transparent")
        self.extra_param_frame.grid(row=1, column=0, columnspan=4, pady=2, sticky="ew")
        self.extra_entries = {}

        # Botones de Importación de Datos
        data_buttons_frame = ctk.CTkFrame(left_panel, fg_color="transparent")
        data_buttons_frame.grid(row=1, column=0, sticky="ew", padx=10, pady=(5, 5))
        
        self.btn_import = ctk.CTkButton(
            data_buttons_frame, 
            text="Importar de Generador", 
            command=self.import_from_generator,
            fg_color="#1E6AA5",
            hover_color="#144A75"
        )
        self.btn_import.pack(side="left", padx=5)

        self.data_info_label = ctk.CTkLabel(
            data_buttons_frame, 
            text="Datos listos: 0", 
            font=ctk.CTkFont(slant="italic")
        )
        self.data_info_label.pack(side="left", padx=15)

        # Caja de entrada de datos (Text Box)
        ctk.CTkLabel(left_panel, text="Ingrese o edite los números (r_i):", font=ctk.CTkFont(size=12)).grid(row=2, column=0, padx=10, pady=(5, 0), sticky="w")
        
        self.txt_data = ctk.CTkTextbox(left_panel, font=ctk.CTkFont(size=12))
        self.txt_data.grid(row=3, column=0, sticky="nsew", padx=10, pady=(5, 10))
        self.txt_data.insert("0.0", "# Pegue sus datos aquí (separados por coma, espacios o salto de línea)")

        # Botón Ejecutar
        self.btn_run = ctk.CTkButton(
            left_panel, 
            text="Ejecutar Prueba Estadística", 
            command=self.run_test,
            fg_color="#2A9D8F",
            hover_color="#264653",
            font=ctk.CTkFont(size=14, weight="bold"),
            height=35
        )
        self.btn_run.grid(row=4, column=0, sticky="ew", padx=10, pady=(0, 10))

        # ----- 2.2 PANEL DERECHO: DIAGNÓSTICO Y RESULTADOS -----
        right_panel = ctk.CTkFrame(main_content)
        right_panel.grid(row=0, column=1, sticky="nsew", padx=(5, 0), pady=0)
        right_panel.grid_rowconfigure(2, weight=1) # El área de detalles paso a paso se estira
        right_panel.grid_columnconfigure(0, weight=1)

        # 2.2.1 Banner de Estado (Pasó / Rechazó)
        self.banner_frame = ctk.CTkFrame(right_panel, height=80, fg_color="#3a3a3a")
        self.banner_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        self.banner_frame.grid_propagate(False)
        self.banner_frame.grid_rowconfigure(0, weight=1)
        self.banner_frame.grid_columnconfigure(0, weight=1)

        self.banner_label = ctk.CTkLabel(
            self.banner_frame,
            text="Esperando datos para ejecutar la prueba...",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="white"
        )
        self.banner_label.grid(row=0, column=0, sticky="nsew")

        # 2.2.2 Métricas Numéricas Rápidas (Valores Z, Chi, D, etc.)
        self.metrics_frame = ctk.CTkFrame(right_panel)
        self.metrics_frame.grid(row=1, column=0, sticky="ew", padx=10, pady=5)
        self.metrics_frame.grid_columnconfigure((0, 1), weight=1)
        
        self.lbl_calc_stat = ctk.CTkLabel(self.metrics_frame, text="Estadístico Calculado: -", font=ctk.CTkFont(size=13, weight="bold"))
        self.lbl_calc_stat.grid(row=0, column=0, padx=10, pady=10, sticky="w")

        self.lbl_crit_stat = ctk.CTkLabel(self.metrics_frame, text="Estadístico Crítico / Límites: -", font=ctk.CTkFont(size=13, weight="bold"))
        self.lbl_crit_stat.grid(row=0, column=1, padx=10, pady=10, sticky="w")

        # 2.2.3 Área de Tabla Paso a Paso o Resultados Avanzados
        self.details_container = ctk.CTkFrame(right_panel)
        self.details_container.grid(row=2, column=0, sticky="nsew", padx=10, pady=(5, 10))
        self.details_container.grid_rowconfigure(0, weight=1)
        self.details_container.grid_columnconfigure(0, weight=1)

        # Label informativo por defecto
        self.lbl_instruction = ctk.CTkLabel(
            self.details_container,
            text="Los detalles matemáticos paso a paso\n(tabla de intervalos, valores ordenados, etc.)\nse mostrarán aquí después de ejecutar la prueba.",
            font=ctk.CTkFont(size=12, slant="italic")
        )
        self.lbl_instruction.grid(row=0, column=0)

        # Inicialización de widgets de subtablas (se ocultarán/mostrarán según la prueba)
        self.tree_details = None
        self.textbox_details = None

    def on_show(self):
        # Al mostrar esta pestaña, verificar si hay datos en el estado global
        gen_numbers = self.controller.shared_data.get("generated_numbers", [])
        self.data_info_label.configure(text=f"Datos listos: {len(gen_numbers)}")

    def on_test_change(self, value):
        # Limpiar inputs extra
        for widget in self.extra_param_frame.winfo_children():
            widget.destroy()
        self.extra_entries = {}

        if value == "Prueba Chi-cuadrada":
            # Input opcional para número de intervalos
            ctk.CTkLabel(self.extra_param_frame, text="Intervalos (k):").grid(row=0, column=0, padx=5, pady=5, sticky="e")
            ent_k = ctk.CTkEntry(self.extra_param_frame, width=90, placeholder_text="Auto (√N)")
            ent_k.grid(row=0, column=1, padx=5, pady=5, sticky="w")
            self.extra_entries["intervals"] = ent_k

    def import_from_generator(self):
        gen_numbers = self.controller.shared_data.get("generated_numbers", [])
        if not gen_numbers:
            messagebox.showwarning("Advertencia", "No hay datos generados aún en la pestaña de Generadores.")
            return
        
        # Limpiar y escribir en el textbox
        self.txt_data.delete("0.0", "end")
        self.txt_data.insert("0.0", ", ".join([f"{num:.5f}" for num in gen_numbers]))
        self.data_info_label.configure(text=f"Datos listos: {len(gen_numbers)}")

    def _parse_input_data(self):
        # Leer texto de la caja
        text = self.txt_data.get("0.0", "end")
        
        # Reemplazar comas, espacios y saltos de línea por espacios simples
        text_clean = text.replace(",", " ").replace("\n", " ").replace("\t", " ")
        tokens = text_clean.split()
        
        data = []
        for t in tokens:
            # Omitir comentarios o textos no numéricos simples
            if t.startswith("#"):
                continue
            try:
                val = float(t)
                # Validar que los números estén en el rango [0, 1]
                if val < 0.0 or val > 1.0:
                    raise ValueError(f"El número {val} está fuera del rango [0, 1]")
                data.append(val)
            except ValueError as ve:
                if "#" not in t:
                    raise ValueError(f"Valor no numérico o inválido detectado: '{t}'")
                    
        if len(data) == 0:
            raise ValueError("No se encontraron números en el cuadro de texto.")
        return data

    def run_test(self):
        try:
            data = self._parse_input_data()
        except Exception as e:
            messagebox.showerror("Error en datos", str(e))
            return
            
        test_type = self.test_var.get()
        alpha = float(self.alpha_var.get())

        # Limpiar contenedor de detalles
        for widget in self.details_container.winfo_children():
            widget.destroy()

        try:
            if test_type == "Prueba de Medias":
                res = mean_test(data, alpha)
                self.show_mean_results(res)
            elif test_type == "Prueba de Varianza":
                res = variance_test(data, alpha)
                self.show_variance_results(res)
            elif test_type == "Prueba Chi-cuadrada":
                # Leer intervalos si se especificaron
                intervals_val = None
                if "intervals" in self.extra_entries:
                    k_str = self.extra_entries["intervals"].get().strip()
                    if k_str:
                        intervals_val = int(k_str)
                        if intervals_val <= 1:
                            raise ValueError("El número de intervalos debe ser mayor que 1.")
                
                res = chi_squared_test(data, alpha, intervals_val)
                self.show_chi2_results(res)
            elif test_type == "Prueba Kolmogorov-Smirnov (KS)":
                res = kolmogorov_smirnov_test(data, alpha)
                self.show_ks_results(res)
        except Exception as e:
            messagebox.showerror("Error en ejecución", f"No se pudo completar la prueba: {str(e)}")

    def _set_banner(self, passed: bool, msg: str):
        if passed:
            self.banner_frame.configure(fg_color="#2D6A4F") # Verde éxito
            self.banner_label.configure(text=f"PRUEBA ACEPTADA (Pasa) \n{msg}", text_color="white")
        else:
            self.banner_frame.configure(fg_color="#D90429") # Rojo fallo
            self.banner_label.configure(text=f"PRUEBA RECHAZADA (No Pasa) \n{msg}", text_color="white")

    # ------------------ MOSTRAR RESULTADOS ESPECÍFICOS ------------------

    def show_mean_results(self, res):
        # 1. Configurar Banner
        self._set_banner(
            res["passed"], 
            f"El conjunto de números pasa la prueba de medias con α = {res['alpha']}"
        )
        
        # 2. Configurar métricas rápidas
        self.lbl_calc_stat.configure(text=f"Estadístico Z0: {res['z0']:.5f}")
        self.lbl_crit_stat.configure(text=f"Z crítico (±): {res['z_critical']:.5f}")

        # 3. Explicación detallada
        tb = ctk.CTkTextbox(self.details_container, font=ctk.CTkFont(size=12))
        tb.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        
        explicacion = (
            f"--- DETALLES MATEMÁTICOS DE LA PRUEBA DE MEDIAS ---\n\n"
            f"Hipótesis:\n"
            f"  * H0: µ = 0.5 (La muestra tiene una media esperada igual a 0.5)\n"
            f"  * H1: µ != 0.5 (La muestra difiere significativamente de 0.5)\n\n"
            f"Parámetros calculados:\n"
            f"  * Cantidad de números (N): {res['n']}\n"
            f"  * Media muestral (Promedio): {res['mean']:.6f}\n"
            f"  * Nivel de significancia (alpha): {res['alpha']}\n"
            f"  * Desviación estándar teórica (sigma): 1 / √12 ≈ 0.288675\n\n"
            f"Cálculo del Estadístico Z0:\n"
            f"  Z0 = (Media - 0.5) * √12 * √N\n"
            f"  Z0 = ({res['mean']:.6f} - 0.5) * 3.4641 * {np.sqrt(res['n']):.4f} = {res['z0']:.5f}\n\n"
            f"Criterio de Aceptación:\n"
            f"  Se acepta H0 si |Z0| <= Z_critico\n"
            f"  |{res['z0']:.5f}| <= {res['z_critical']:.5f}  ->  "
            f"{'Se acepta H0 (Pasa la prueba)' if res['passed'] else 'Se rechaza H0 (No pasa la prueba)'}\n\n"
            f"Interpretación:\n"
            f"  {'Los números generados son estadísticamente balanceados alrededor de 0.5 (buen comportamiento de medias).' if res['passed'] else 'La media difiere de 0.5, los números muestran un sesgo hacia arriba o hacia abajo.'}"
        )
        tb.insert("0.0", explicacion)
        tb.configure(state="disabled")

    def show_variance_results(self, res):
        # 1. Banner
        self._set_banner(
            res["passed"], 
            f"El conjunto de números pasa la prueba de varianza con α = {res['alpha']}"
        )

        # 2. Métricas
        self.lbl_calc_stat.configure(text=f"Estadístico Chi2_0: {res['chi2_0']:.5f}")
        self.lbl_crit_stat.configure(text=f"Límites [LI, LS]: [{res['lower_limit']:.5f}, {res['upper_limit']:.5f}]")

        # 3. Explicación
        tb = ctk.CTkTextbox(self.details_container, font=ctk.CTkFont(size=12))
        tb.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)

        explicacion = (
            f"--- DETALLES MATEMÁTICOS DE LA PRUEBA DE VARIANZA ---\n\n"
            f"Hipótesis:\n"
            f"  * H0: σ² = 1/12 ≈ 0.08333 (La varianza es estadísticamente igual a la teórica)\n"
            f"  * H1: σ² != 1/12 (La varianza difiere de la distribución uniforme)\n\n"
            f"Parámetros calculados:\n"
            f"  * Cantidad de números (N): {res['n']}\n"
            f"  * Grados de libertad (gl = N - 1): {res['n'] - 1}\n"
            f"  * Varianza muestral (S²): {res['variance']:.6f}\n"
            f"  * Varianza esperada (σ²): {res['expected_variance']:.6f}\n\n"
            f"Cálculo del Estadístico Chi2_0:\n"
            f"  Chi2_0 = ((N - 1) * S²) / σ² = 12 * (N - 1) * S²\n"
            f"  Chi2_0 = 12 * {res['n'] - 1} * {res['variance']:.6f} = {res['chi2_0']:.5f}\n\n"
            f"Criterio de Aceptación:\n"
            f"  Se acepta H0 si Lim_Inferior <= Chi2_0 <= Lim_Superior\n"
            f"  * Límite Inferior (Chi2_{1-res['alpha']/2:.3f}, {res['n']-1}): {res['lower_limit']:.5f}\n"
            f"  * Límite Superior (Chi2_{res['alpha']/2:.3f}, {res['n']-1}): {res['upper_limit']:.5f}\n"
            f"  {res['lower_limit']:.5f} <= {res['chi2_0']:.5f} <= {res['upper_limit']:.5f}  ->  "
            f"{'Se acepta H0 (Pasa la prueba)' if res['passed'] else 'Se rechaza H0 (No pasa la prueba)'}\n\n"
            f"Interpretación:\n"
            f"  {'Los números están uniformemente dispersos (buen comportamiento de varianza).' if res['passed'] else 'La dispersión de los números no es la esperada para una distribución uniforme.'}"
        )
        tb.insert("0.0", explicacion)
        tb.configure(state="disabled")

    def show_chi2_results(self, res):
        # 1. Banner
        self._set_banner(
            res["passed"], 
            f"El conjunto de números es uniforme según la prueba Chi-cuadrada con α = {res['alpha']}"
        )

        # 2. Métricas
        self.lbl_calc_stat.configure(text=f"Chi2 calculado: {res['chi2_0']:.5f}")
        self.lbl_crit_stat.configure(text=f"Chi2 crítico: {res['chi2_critical']:.5f}")

        # 3. Mostrar Tabla de Frecuencias
        table_container = ctk.CTkFrame(self.details_container)
        table_container.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        table_container.grid_rowconfigure(1, weight=1)
        table_container.grid_columnconfigure(0, weight=1)

        info_label = ctk.CTkLabel(
            table_container, 
            text=f"Tabla de Intervalos y Frecuencias (k = {res['num_intervals']} intervalos, gl = {res['df']})",
            font=ctk.CTkFont(size=12, weight="bold")
        )
        info_label.grid(row=0, column=0, pady=5, sticky="w")

        # Configurar Treeview
        columns = ("intervalo", "oi", "ei", "error")
        tree = ttk.Treeview(table_container, style="Custom.Treeview", show="headings", columns=columns)
        tree.grid(row=1, column=0, sticky="nsew")

        tree.column("intervalo", width=120, anchor="center")
        tree.column("oi", width=80, anchor="center")
        tree.column("ei", width=80, anchor="center")
        tree.column("error", width=120, anchor="center")

        tree.heading("intervalo", text="Intervalo [LI, LS)")
        tree.heading("oi", text="Frec. Obs (Oi)")
        tree.heading("ei", text="Frec. Esp (Ei)")
        tree.heading("error", text="(Oi - Ei)^2 / Ei")

        # Barra de desplazamiento
        vsb = ttk.Scrollbar(table_container, orient="vertical", command=tree.yview)
        vsb.grid(row=1, column=1, sticky="ns")
        tree.configure(yscrollcommand=vsb.set)

        for row in res["intervals"]:
            oi = row["observed"]
            ei = row["expected"]
            err = (oi - ei) ** 2 / ei
            tree.insert("", "end", values=(row["interval"], oi, f"{ei:.2f}", f"{err:.5f}"))

        # Fila de totales en la parte inferior o texto
        text_bg = "dark" if ctk.get_appearance_mode() == "Dark" else "light"
        totales_label = ctk.CTkLabel(
            table_container,
            text=f"Suma (Chi2_0) = {res['chi2_0']:.5f}   |   Valor Crítico = {res['chi2_critical']:.5f}   |   ¿Pasa? {'SÍ' if res['passed'] else 'NO'}",
            font=ctk.CTkFont(size=12, weight="bold")
        )
        totales_label.grid(row=2, column=0, columnspan=2, pady=5)

    def show_ks_results(self, res):
        # 1. Banner
        self._set_banner(
            res["passed"], 
            f"El conjunto de números es uniforme según la prueba KS con α = {res['alpha']}"
        )

        # 2. Métricas
        self.lbl_calc_stat.configure(text=f"D calculado: {res['d_calc']:.5f}")
        self.lbl_crit_stat.configure(text=f"D crítico: {res['d_critical']:.5f} | p-val: {res['p_value']:.4e}")

        # 3. Mostrar la tabla ordenada de datos para K-S (Primeros 100 por rendimiento)
        table_container = ctk.CTkFrame(self.details_container)
        table_container.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        table_container.grid_rowconfigure(1, weight=1)
        table_container.grid_columnconfigure(0, weight=1)

        limit_info = "Mostrando primeros 100 datos ordenados" if res["n"] > 100 else "Mostrando datos ordenados"
        info_label = ctk.CTkLabel(
            table_container, 
            text=f"Tabla de Distribución Acumulada para KS ({limit_info})",
            font=ctk.CTkFont(size=12, weight="bold")
        )
        info_label.grid(row=0, column=0, pady=5, sticky="w")

        # Configurar Treeview
        columns = ("i", "ri", "i_n", "i1_n", "d_plus", "d_minus")
        tree = ttk.Treeview(table_container, style="Custom.Treeview", show="headings", columns=columns)
        tree.grid(row=1, column=0, sticky="nsew")

        tree.column("i", width=50, anchor="center")
        tree.column("ri", width=80, anchor="center")
        tree.column("i_n", width=80, anchor="center")
        tree.column("i1_n", width=80, anchor="center")
        tree.column("d_plus", width=90, anchor="center")
        tree.column("d_minus", width=90, anchor="center")

        tree.heading("i", text="i")
        tree.heading("ri", text="ri ordenado")
        tree.heading("i_n", text="i / N")
        tree.heading("i1_n", text="(i - 1) / N")
        tree.heading("d_plus", text="D+ (i/N - ri)")
        tree.heading("d_minus", text="D- (ri - (i-1)/N)")

        # Barra de desplazamiento
        vsb = ttk.Scrollbar(table_container, orient="vertical", command=tree.yview)
        vsb.grid(row=1, column=1, sticky="ns")
        tree.configure(yscrollcommand=vsb.set)

        # Mostrar sólo los primeros 100 registros para evitar congelamiento de UI en muestras gigantes
        detail_list = res["details"]
        if len(detail_list) > 100:
            display_list = detail_list[:100]
        else:
            display_list = detail_list

        for row in display_list:
            tree.insert(
                "", 
                "end", 
                values=(
                    row["i"], 
                    f"{row['ri']:.5f}", 
                    f"{row['i_div_n']:.5f}", 
                    f"{row['i_minus_1_div_n']:.5f}", 
                    f"{row['d_plus']:.5f}", 
                    f"{row['d_minus']:.5f}"
                )
            )

        footer_label = ctk.CTkLabel(
            table_container,
            text=f"D_max = {res['d_calc']:.5f}   |   D_crítico = {res['d_critical']:.5f}   |   p-valor = {res['p_value']:.5f}",
            font=ctk.CTkFont(size=12, weight="bold")
        )
        footer_label.grid(row=2, column=0, columnspan=2, pady=5)
