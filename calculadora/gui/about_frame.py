import customtkinter as ctk

class AboutFrame(ctk.CTkFrame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        # Grid principal
        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Título
        title_label = ctk.CTkLabel(
            self, 
            text="Fórmulas, Métodos y Documentación", 
            font=ctk.CTkFont(size=20, weight="bold")
        )
        title_label.grid(row=0, column=0, padx=20, pady=(15, 5), sticky="w")

        # Scrollable frame para el contenido
        scroll_frame = ctk.CTkScrollableFrame(self)
        scroll_frame.grid(row=1, column=0, sticky="nsew", padx=15, pady=10)
        scroll_frame.grid_columnconfigure(0, weight=1)

        # ------------------ SECCIÓN 1: GENERADORES ------------------
        gen_card = ctk.CTkFrame(scroll_frame)
        gen_card.grid(row=0, column=0, sticky="ew", padx=10, pady=10)
        gen_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            gen_card, 
            text="1. Algoritmos de Generación de Números Pseudoaleatorios", 
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color="#2A9D8F"
        ).grid(row=0, column=0, padx=15, pady=(10, 5), sticky="w")

        # Explicación de Cuadrados Medios
        cm_text = (
            "• Método de los Cuadrados Medios:\n"
            "  Propuesto por Von Neumann y Metropolis en 1946. Parte de una semilla X0 de D dígitos (D debe ser par).\n"
            "  1. Se eleva X0 al cuadrado (X0²).\n"
            "  2. Si el resultado tiene menos de 2*D dígitos, se agregan ceros a la izquierda.\n"
            "  3. Se extraen los D dígitos centrales para formar X1.\n"
            "  4. El número pseudoaleatorio es: r0 = X1 / 10^D.\n"
            "  5. Se repite el proceso tomando X1 como la nueva semilla."
        )
        ctk.CTkLabel(
            gen_card, 
            text=cm_text, 
            justify="left", 
            font=ctk.CTkFont(size=12)
        ).grid(row=1, column=0, padx=20, pady=5, sticky="w")

        # Explicación de Generador Congruencial Lineal
        lcg_text = (
            "• Generador Congruencial Lineal (LCG):\n"
            "  Propuesto por Lehmer en 1951. Utiliza una relación de recurrencia:\n"
            "     Xi+1 = (a * Xi + c) mod m\n"
            "  Donde:\n"
            "     - X0 = Semilla inicial (X0 > 0)\n"
            "     - a = Multiplicador (a > 0)\n"
            "     - c = Constante aditiva o incremento (c >= 0)\n"
            "     - m = Módulo (m > Xi, a, c)\n"
            "  El número pseudoaleatorio se obtiene como: ri = Xi+1 / m\n"
            "  El periodo máximo posible es 'm', y se alcanza si se cumplen las condiciones del teorema de Hull-Dobell."
        )
        ctk.CTkLabel(
            gen_card, 
            text=lcg_text, 
            justify="left", 
            font=ctk.CTkFont(size=12)
        ).grid(row=2, column=0, padx=20, pady=5, sticky="w")

        # Explicación de Generador Congruencial Multiplicativo
        lcm_text = (
            "• Generador Congruencial Multiplicativo:\n"
            "  Es una variante del congruencial lineal donde la constante aditiva c = 0:\n"
            "     Xi+1 = (a * Xi) mod m\n"
            "  El número pseudoaleatorio se obtiene como: ri = Xi+1 / m\n"
            "  Requiere que la semilla X0 sea coprima con m (normalmente un número impar si m es potencia de 2)."
        )
        ctk.CTkLabel(
            gen_card, 
            text=lcm_text, 
            justify="left", 
            font=ctk.CTkFont(size=12)
        ).grid(row=3, column=0, padx=20, pady=(5, 15), sticky="w")

        # ------------------ SECCIÓN 2: PRUEBAS ESTADÍSTICAS ------------------
        test_card = ctk.CTkFrame(scroll_frame)
        test_card.grid(row=1, column=0, sticky="ew", padx=10, pady=10)
        test_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            test_card, 
            text="2. Pruebas Estadísticas de Aleatoriedad", 
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color="#E76F51"
        ).grid(row=0, column=0, padx=15, pady=(10, 5), sticky="w")

        # Explicación de Prueba de Medias
        mean_text = (
            "• Prueba de Medias (Uniformidad de la Media):\n"
            "  Determina si la media muestral es consistente con la media teórica de una distribución uniforme U(0,1), la cual es 0.5.\n"
            "  - Hipótesis: H0: µ = 0.5 vs H1: µ != 0.5\n"
            "  - Varianza teórica de U(0,1): σ² = 1/12\n"
            "  - Estadístico Z0 = (Promedio - 0.5) / (σ / √N) = (Promedio - 0.5) * √12 * √N\n"
            "  - Criterio: Aceptar H0 si |Z0| <= Z_(α/2). En caso contrario, se rechaza."
        )
        ctk.CTkLabel(
            test_card, 
            text=mean_text, 
            justify="left", 
            font=ctk.CTkFont(size=12)
        ).grid(row=1, column=0, padx=20, pady=5, sticky="w")

        # Explicación de Prueba de Varianza
        var_text = (
            "• Prueba de Varianza:\n"
            "  Evalúa si la dispersión (varianza) de la muestra es estadísticamente igual a la varianza teórica de U(0,1), es decir, 1/12 ≈ 0.08333.\n"
            "  - Hipótesis: H0: σ² = 1/12 vs H1: σ² != 1/12\n"
            "  - Estadístico Chi2_0 = ((N - 1) * S²) / σ² = 12 * (N - 1) * S²  (donde S² es la varianza muestral)\n"
            "  - Criterio: Aceptar H0 si  χ²_(1-α/2, N-1) <= Chi2_0 <= χ²_(α/2, N-1). De lo contrario, se rechaza."
        )
        ctk.CTkLabel(
            test_card, 
            text=var_text, 
            justify="left", 
            font=ctk.CTkFont(size=12)
        ).grid(row=2, column=0, padx=20, pady=5, sticky="w")

        # Explicación de Prueba Chi-Cuadrada
        chi_text = (
            "• Prueba Chi-Cuadrada (Uniformidad en Intervalos):\n"
            "  Compara la frecuencia con la que los números caen en diferentes subintervalos con la frecuencia teórica esperada.\n"
            "  - Hipótesis: H0: Los números se distribuyen uniformemente vs H1: No se distribuyen uniformemente\n"
            "  - Se divide [0,1) en k intervalos. Frecuencia esperada Ei = N / k.\n"
            "  - Estadístico Chi2_0 = ∑ (Oi - Ei)² / Ei  (donde Oi es la frecuencia observada en el intervalo i)\n"
            "  - Criterio: Aceptar H0 si Chi2_0 <= χ²_(α, k-1). De lo contrario, se rechaza."
        )
        ctk.CTkLabel(
            test_card, 
            text=chi_text, 
            justify="left", 
            font=ctk.CTkFont(size=12)
        ).grid(row=3, column=0, padx=20, pady=5, sticky="w")

        # Explicación de Prueba Kolmogorov-Smirnov
        ks_text = (
            "• Prueba de Kolmogorov-Smirnov (KS):\n"
            "  Prueba de uniformidad recomendada para muestras pequeñas (N < 100). Compara la función de distribución acumulada empírica Sn(x)\n"
            "  con la distribución acumulada teórica F(x) = x.\n"
            "  - Hipótesis: H0: Los números son uniformes vs H1: No son uniformes\n"
            "  - Se ordenan los números de menor a mayor: r1 <= r2 <= ... <= rN.\n"
            "  - Se calculan las desviaciones:\n"
            "       D+ = max_i [ i/N - ri ]   y   D- = max_i [ ri - (i-1)/N ]\n"
            "  - Estadístico D = max(D+, D-)\n"
            "  - Criterio: Aceptar H0 si D <= D_(α, N). De lo contrario, se rechaza."
        )
        ctk.CTkLabel(
            test_card, 
            text=ks_text, 
            justify="left", 
            font=ctk.CTkFont(size=12)
        ).grid(row=4, column=0, padx=20, pady=(5, 15), sticky="w")

        # ------------------ SECCIÓN 3: DETALLES DE DESARROLLO ------------------
        dev_card = ctk.CTkFrame(scroll_frame)
        dev_card.grid(row=2, column=0, sticky="ew", padx=10, pady=10)
        dev_card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            dev_card, 
            text="3. Detalles del Proyecto y Librerías Utilizadas", 
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color="#1E6AA5"
        ).grid(row=0, column=0, padx=15, pady=(10, 5), sticky="w")

        dev_text = (
            "• Lenguaje: Python 3.10+\n"
            "• Interfaz Gráfica: CustomTkinter (envoltura moderna de Tkinter con soporte para temas visuales)\n"
            "• Procesamiento y Cálculos Científicos:\n"
            "  - NumPy: Manejo eficiente de vectores numéricos y cálculos de medias/varianzas.\n"
            "  - SciPy (scipy.stats): Obtención exacta de distribuciones críticas (Normal Z, Chi-cuadrada y Kolmogorov-Smirnov).\n"
            "• Visualización de Datos:\n"
            "  - Matplotlib (embebido en Tkinter): Renderizado en tiempo real de histogramas y gráficos de dispersión."
        )
        ctk.CTkLabel(
            dev_card, 
            text=dev_text, 
            justify="left", 
            font=ctk.CTkFont(size=12)
        ).grid(row=1, column=0, padx=20, pady=(5, 15), sticky="w")
