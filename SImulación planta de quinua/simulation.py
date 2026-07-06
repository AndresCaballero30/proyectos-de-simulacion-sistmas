import numpy as np
from scipy.integrate import solve_ivp

def lotka_volterra(t, z, alpha, beta, delta, gamma):
    """
    Ecuaciones diferenciales del modelo Lotka-Volterra.
    z[0] = x (stock de quinua)
    z[1] = y (capacidad/nivel de procesamiento)
    """
    x, y = z
    dxdt = alpha * x - beta * x * y
    dydt = delta * x * y - gamma * y
    return [dxdt, dydt]

def run_simulation(x0, y0, alpha, beta, delta, gamma, t_max, steps):
    """
    Ejecuta la simulación usando solve_ivp de scipy.
    """
    t_eval = np.linspace(0, t_max, steps)
    sol = solve_ivp(
        fun=lotka_volterra,
        t_span=[0, t_max],
        y0=[x0, y0],
        args=(alpha, beta, delta, gamma),
        t_eval=t_eval,
        method='RK45'
    )
    return sol.t, sol.y[0], sol.y[1]
