# Calculadora de Simulación y Pruebas de Aleatoriedad

Este proyecto es una herramienta interactiva de escritorio desarrollada en **Python** utilizando **CustomTkinter** para la interfaz gráfica, **Matplotlib** para las visualizaciones y **SciPy/NumPy** para los cálculos estadísticos. 

La calculadora permite generar números pseudoaleatorios utilizando diversos métodos y realizar pruebas estadísticas de aleatoriedad para determinar si los datos generados (o cargados externamente) se distribuyen de forma uniforme e independiente.

---

## Tecnologías y Librerías Utilizadas

*   **Lenguaje:** Python 3.10+
*   **Interfaz Gráfica:**
    *   `customtkinter`: Proporciona una interfaz moderna con esquinas redondeadas, animaciones suaves y soporte para cambio dinámico entre modo oscuro y claro.
*   **Lógica y Matemáticas:**
    *   `numpy`: Para el cálculo de medias, varianzas y manejo eficiente de vectores de datos.
    *   `scipy.stats`: Para calcular de forma precisa y exacta los valores críticos de la distribución Normal estándar (Z), Chi-cuadrada ($\chi^2$) y Kolmogorov-Smirnov (KS).
*   **Visualización:**
    *   `matplotlib`: Embebida en Tkinter para graficar el histograma de frecuencias y el gráfico de dispersión de los números pseudoaleatorios.

---

## Módulos Incluidos

### 1. Generación de Números Pseudoaleatorios ($r_i$)
El sistema permite simular y ver paso a paso la generación de números mediante tres métodos clásicos:
*   **Método de Cuadrados Medios:** Generación de números a partir de una semilla inicial de $D$ dígitos, elevándola al cuadrado y extrayendo los dígitos centrales.
*   **Generador Congruencial Lineal (LCG):** Algoritmo clásico basado en la fórmula recursiva $X_{n+1} = (a \cdot X_n + c) \pmod m$ con $r_n = X_{n+1} / m$.
*   **Generador Congruencial Multiplicativo:** Variante congruencial que elimina la constante aditiva ($c = 0$), basándose en $X_{n+1} = (a \cdot X_n) \pmod m$.

### 2. Pruebas Estadísticas de Aleatoriedad
Recibe los números generados o una secuencia externa copiada por el usuario para validar si pasan las siguientes pruebas:
*   **Prueba de Medias (Promedio):** Comprueba si la media de los datos es estadísticamente equivalente a $0.5$ (la media de una distribución uniforme ideal en el rango $[0, 1)$).
*   **Prueba de Varianza:** Comprueba si la dispersión de los datos es estadísticamente equivalente a la teórica de $1/12 \approx 0.08333$.
*   **Prueba Chi-cuadrada ($\chi^2$):** Evalúa la uniformidad en intervalos dividiendo el rango $[0, 1)$ en $k$ partes iguales y comparando las frecuencias observadas frente a las esperadas.
*   **Prueba Kolmogorov-Smirnov (KS):** Prueba de uniformidad óptima para muestras pequeñas, que compara la distribución empírica acumulada con la distribución acumulada teórica uniforme.

---

## Capturas de Pantalla

*   **Generador de Números Pseudoaleatorios:**
    ![Generador de Números](images/pseudoaleatorio.png)
*   **Pruebas Estadísticas:**
    ![Pruebas Estadísticas](images/pruebas.png)
*   **Fórmulas y Acerca de:**
    ![Fórmulas](images/formulas.png)

---

## Instrucciones de Instalación y Ejecución

### Requisitos Previos
Asegúrate de tener instalado Python en tu sistema (versión 3.10 o superior) y la herramienta `pip`.

### Paso 1: Clonar o descargar el proyecto
Descarga o clona este repositorio en tu máquina local:
```bash
git clone <url-de-tu-repositorio-en-github>
cd calculadora
```

### Paso 2: Instalar las dependencias
Instala los paquetes necesarios utilizando el archivo `requirements.txt` adjunto:
```bash
pip install -r requirements.txt
```

### Paso 3: Ejecutar la aplicación
Arranca la aplicación gráfica ejecutando el archivo principal:
```bash
python main.py
```

---

## Estructura del Código

El código está estructurado de manera limpia y modular, separando la lógica matemática de la interfaz de usuario:
*   `main.py`: Punto de entrada de la aplicación.
*   `requirements.txt`: Lista de dependencias del proyecto.
*   `simulation/`:
    *   `generators.py`: Implementación matemática de los algoritmos generadores.
    *   `statistical_tests.py`: Algoritmos de cálculo de medias, varianzas, Chi-cuadrada y Kolmogorov-Smirnov.
*   `gui/`:
    *   `app.py`: Ventana principal que administra la barra lateral y navegación de la app.
    *   `generator_frame.py`: Frame para configurar, generar, visualizar tablas y gráficos interactivos de los números.
    *   `test_frame.py`: Frame para cargar datos y ejecutar las cuatro pruebas estadísticas con su reporte y diagnóstico paso a paso.
    *   `about_frame.py`: Panel de ayuda interactiva con las fórmulas matemáticas del curso.
