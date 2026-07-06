# Simulación de Propagación de COVID-19 mediante Autómatas Celulares

Este proyecto es una herramienta interactiva desarrollada en **Python** que modela y simula la propagación de una enfermedad contagiosa (como el COVID-19) en una población utilizando el paradigma de **Autómatas Celulares (AC)**.

La simulación cuenta con una interfaz gráfica moderna (desarrollada con `customtkinter` y `matplotlib`) que permite configurar múltiples parámetros en tiempo real, observar el comportamiento de contagio sobre una cuadrícula y analizar gráficamente las curvas epidémicas clásicas (SIRD).

![Captura de pantalla de la interfaz](assets/screenshot.png)

---

## 🛠️ Tecnologías y Librerías Utilizadas

El desarrollo del proyecto está basado en el ecosistema científico de Python:

- **Python (>= 3.8)**: Lenguaje principal de desarrollo.
- **NumPy**: Para la computación matricial de alta eficiencia y la manipulación de la rejilla.
- **CustomTkinter**: Para una interfaz gráfica moderna (Dark Mode) con componentes Premium y fluidos.
- **Matplotlib**: Para incrustar gráficos estadísticos temporales dinámicos (evolución SIRD) en tiempo real.
- **Pillow (PIL)**: Para el renderizado ultra-rápido de la rejilla (convertida desde matrices NumPy) en el Canvas de Tkinter.

---

## 🔬 Modelo de Autómatas Celulares y Reglas de Transición

La población se representa mediante una cuadrícula bidimensional de tamaño $N \times M$. Cada celda equivale a un individuo y puede adoptar uno de los siguientes **cinco estados**:

1. **Sano (Susceptible - `S`)**: Individuo libre de infección pero vulnerable al contagio.
2. **Infectado (`I`)**: Individuo portador de la enfermedad. Puede contagiar a otros, recuperarse o fallecer.
3. **Recuperado (Inmune - `R`)**: Individuo que ha superado la infección y ha desarrollado inmunidad (temporal o permanente).
4. **Fallecido (`D`)**: Individuo que ha muerto a causa de la enfermedad. Representa un estado terminal e inactivo.
5. **Vacío (`V`)**: Espacio físico desocupado. Permite modelar densidades de población realistas y flujos de movilidad.

### Reglas de Transición Epidémicas

En cada unidad de tiempo (día de la simulación), todas las celdas se actualizan simultáneamente de acuerdo con las siguientes reglas locales (utilizando una **vecindad de Moore** de 8 celdas adyacentes):

#### 1. Proceso de Contagio (Sana $\rightarrow$ Infectada)
Un individuo sano ($S$) se infectará con una probabilidad que depende de la cantidad de vecinos infectados a su alrededor ($k$) y de la probabilidad de transmisión básica del virus ($p$):
$$P(\text{contagio}) = 1 - (1 - p \times f_{\text{mascarilla}})^k$$
*   Donde $f_{\text{mascarilla}}$ es el factor de mitigación si se implementa el uso obligatorio de mascarillas.
*   Si un número aleatorio uniforme es menor que $P(\text{contagio})$, la celda transiciona a **Infectada** y comienza su contador de días de enfermedad en $1$.

#### 2. Curso de la Infección (Infectada $\rightarrow$ Fallecida / Recuperada)
Un individuo infectado ($I$) realiza un seguimiento diario de sus días de infección ($d$).
*   **Mortalidad diaria:** Para una probabilidad de muerte acumulada $M$ durante todo el período de enfermedad de $T$ días (tiempo de recuperación), la probabilidad diaria de fallecer ($p_d$) se calcula como:
    $$p_d = 1 - (1 - M)^{1/T}$$
*   En cada paso, el individuo tiene una probabilidad $p_d$ de cambiar al estado **Fallecido**.
*   Si el individuo sobrevive y sus días de infección alcanzan el **Tiempo de Recuperación** ($d \ge T$), transiciona a **Recuperado**.

#### 3. Pérdida de Inmunidad (Recuperada $\rightarrow$ Sana)
Si se configura una probabilidad de pérdida de inmunidad mayor que cero ($p_{\text{reinf}} > 0$), un individuo recuperado tiene esa probabilidad diaria de volver a ser susceptible ($S$), permitiendo simular modelos del tipo **SIRS** (reinfecciones).

---

## ⚡ Características Avanzadas (Mejoras y Creatividad)

A diferencia de una simulación estática básica, este proyecto introduce parámetros avanzados para evaluar escenarios complejos:

*    **Movilidad de la Población**: Con una probabilidad configurable, las personas (vivas) intentan moverse a celdas adyacentes vacías. Esto simula el tránsito habitual y genera una propagación mucho más realista.
*    **Uso de Mascarillas**: Permite activar la intervención y configurar su efectividad para reducir de inmediato la probabilidad de transmisión por contacto.
*    **Campaña de Vacunación**: Es posible activar un plan donde diariamente se inmunice un porcentaje determinado de la población susceptible (Sana $\rightarrow$ Recuperada).
*    **Gráfica Dinámica SIRD**: Un gráfico dinámico integrado de Matplotlib que se actualiza paso a paso mostrando la progresión matemática de las curvas de población sana, infectada, recuperada y fallecida.

---

##  Instalación y Ejecución

Sigue estos sencillos pasos para instalar las dependencias y ejecutar el proyecto en tu entorno local:

### Requisitos Previos

Asegúrate de tener instalado Python (versión 3.8 o superior) en tu computadora. Puedes descargarlo desde [python.org](https://www.python.org/).

### 1. Clonar el repositorio
```bash
git clone https://github.com/tu-usuario/simulacion-covid.git
cd simulacion-covid
```

### 2. Instalar dependencias necesarias
Instala las librerías científicas y de diseño a través de `pip`:
```bash
pip install -r requirements.txt
```

### 3. Ejecutar la Simulación
Para iniciar la interfaz interactiva, ejecuta el archivo `main.py`:
```bash
python main.py
```

---

##  Pruebas Unitarias
El proyecto incluye un conjunto de pruebas automatizadas para garantizar la fidelidad matemática de las reglas de transición:
```bash
python -m unittest test_simulation.py
```
