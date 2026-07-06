# Simulación Lotka-Volterra - Planta Procesadora de Quinua

Este proyecto implementa una simulación dinámica basada en el clásico modelo de ecuaciones diferenciales de **Lotka-Volterra** (habitualmente conocido como presa-depredador), adaptado de manera coherente como una analogía industrial para la toma de decisiones en una planta procesadora de quinua.

##  Descripción del Modelo

En esta simulación, la analogía industrial se define de la siguiente manera:
- **Presas ($x$):** Representa el stock de quinua disponible en los almacenes de la planta ($kg$).
- **Depredadores ($y$):** Representa el nivel o capacidad de procesamiento diario de la planta ($kg/día$).

### Ecuaciones del Modelo
$$\frac{dx}{dt} = \alpha x - \beta x y$$
$$\frac{dy}{dt} = \delta x y - \gamma y$$

Donde:
*   $\alpha$ (Tasa de llegada): Frecuencia y volumen de abastecimiento de los productores de quinua.
*   $\beta$ (Tasa de consumo): Ritmo al cual la planta procesa (consume) el stock almacenado por unidad de capacidad.
*   $\delta$ (Tasa de conversión): Capacidad del stock disponible para motivar u obligar un incremento de la capacidad instalada o turnos de trabajo.
*   $\gamma$ (Tasa de reducción): Depreciación, costos, fallas o paradas programadas por mantenimiento.

---

##  Instalación y Requisitos

Asegúrate de tener instalado Python 3.8 o superior. Puedes instalar las librerías necesarias ejecutando:

```bash
pip install -r requirements.txt
```

---

##  Instrucciones de Ejecución

Para iniciar la interfaz interactiva, ejecuta el archivo principal:

```bash
python main.py
```

---

##  Interfaz Gráfica

La aplicación cuenta con una interfaz construida en `CustomTkinter` y `Matplotlib` que ofrece:
1. **Panel de Entrada de Parámetros:** Modificación del stock inicial, tasas de llegada/reducción, tiempo total, etc.
2. **Gráficos Dinámicos:**
   - Evolución temporal de ambas variables ($x$ e $y$).
   - Gráfico de espacio de fases ($x$ vs $y$).
3. **Resumen Numérico:** Visualización de los valores históricos tabulados de la simulación.
