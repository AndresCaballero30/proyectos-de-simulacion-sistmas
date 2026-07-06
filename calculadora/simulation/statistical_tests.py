import numpy as np
import scipy.stats as stats

def mean_test(data: list[float], alpha: float = 0.05):
    """
    Prueba de Medias (Promedio) para determinar si los datos tienen media 0.5.
    H0: mu = 0.5
    H1: mu != 0.5
    """
    n = len(data)
    if n == 0:
        raise ValueError("El conjunto de datos no puede estar vacío.")
        
    mean = np.mean(data)
    z0 = (mean - 0.5) * np.sqrt(12 * n)
    
    z_critical = stats.norm.ppf(1 - alpha / 2)
    
    # Aceptamos H0 si |Z0| <= Z_critico
    passed = abs(z0) <= z_critical
    
    return {
        "n": n,
        "mean": float(mean),
        "z0": float(z0),
        "z_critical": float(z_critical),
        "passed": bool(passed),
        "alpha": alpha
    }

def variance_test(data: list[float], alpha: float = 0.05):
    """
    Prueba de Varianza para determinar si la varianza de los datos es igual a 1/12 (~0.08333).
    H0: sigma^2 = 1/12
    H1: sigma^2 != 1/12
    """
    n = len(data)
    if n <= 1:
        raise ValueError("Se requieren al menos 2 datos para calcular la varianza.")
        
    variance = np.var(data, ddof=1) # ddof=1 para varianza muestral (S^2)
    
    chi2_0 = 12 * (n - 1) * variance
    
    lower_limit = stats.chi2.ppf(alpha / 2, df=n - 1)
    upper_limit = stats.chi2.ppf(1 - alpha / 2, df=n - 1)
    
    passed = lower_limit <= chi2_0 <= upper_limit
    
    return {
        "n": n,
        "variance": float(variance),
        "expected_variance": 1/12,
        "chi2_0": float(chi2_0),
        "lower_limit": float(lower_limit),
        "upper_limit": float(upper_limit),
        "passed": bool(passed),
        "alpha": alpha
    }

def chi_squared_test(data: list[float], alpha: float = 0.05, num_intervals: int = None):
    """
    Prueba Chi-cuadrada (Uniformidad) dividiendo [0,1) en k intervalos de igual tamaño.
    H0: Los datos se distribuyen uniformemente.
    H1: Los datos no se distribuyen uniformemente.
    """
    n = len(data)
    if n == 0:
        raise ValueError("El conjunto de datos no puede estar vacío.")
        
    if num_intervals is None:
        num_intervals = max(5, int(np.sqrt(n)))
        
    expected_freq = n / num_intervals
    
    bins = np.linspace(0.0, 1.0, num_intervals + 1)
    
    # Calcular frecuencias observadas
    observed_freq, _ = np.histogram(data, bins=bins)
    
    # Calcular el estadístico Chi-cuadrada: sum((Oi - Ei)^2 / Ei)
    chi2_0 = np.sum((observed_freq - expected_freq) ** 2 / expected_freq)
    
    # Valor crítico de Chi-cuadrada
    df = num_intervals - 1
    chi2_critical = stats.chi2.ppf(1 - alpha, df=df)
    
    passed = chi2_0 <= chi2_critical
    
    intervals_details = []
    for i in range(num_intervals):
        intervals_details.append({
            "interval": f"[{bins[i]:.2f}, {bins[i+1]:.2f})",
            "observed": int(observed_freq[i]),
            "expected": float(expected_freq)
        })
        
    return {
        "n": n,
        "num_intervals": num_intervals,
        "intervals": intervals_details,
        "chi2_0": float(chi2_0),
        "chi2_critical": float(chi2_critical),
        "df": df,
        "passed": bool(passed),
        "alpha": alpha
    }

def kolmogorov_smirnov_test(data: list[float], alpha: float = 0.05):
    """
    Prueba de Kolmogorov-Smirnov (KS) para Uniformidad.
    Compara la distribución acumulada empírica con la teórica uniforme en [0,1].
    """
    n = len(data)
    if n == 0:
        raise ValueError("El conjunto de datos no puede estar vacío.")
        
    # Ordenar los datos
    sorted_data = np.sort(data)
    
    i_array = np.arange(1, n + 1)
    d_plus = np.max((i_array / n) - sorted_data)
    d_minus = np.max(sorted_data - ((i_array - 1) / n))
    d_calc = max(d_plus, d_minus)
    
    res = stats.kstest(data, 'uniform')
    p_value = res.pvalue
    
    try:
        d_critical = stats.kstwo.ppf(1 - alpha, n)
    except AttributeError:

        if alpha == 0.05:
            d_critical = 1.36 / np.sqrt(n)
        elif alpha == 0.01:
            d_critical = 1.63 / np.sqrt(n)
        elif alpha == 0.10:
            d_critical = 1.22 / np.sqrt(n)
        else:
            # Fallback genérico aproximado
            d_critical = (np.sqrt(-0.5 * np.log(alpha / 2))) / np.sqrt(n)
            
    passed = d_calc <= d_critical
    

    step_by_step = []
    for idx, r in enumerate(sorted_data):
        i = idx + 1
        d_p = (i / n) - r
        d_m = r - ((i - 1) / n)
        step_by_step.append({
            "i": i,
            "ri": float(r),
            "i_div_n": float(i / n),
            "i_minus_1_div_n": float((i - 1) / n),
            "d_plus": float(d_p),
            "d_minus": float(d_m)
        })
        
    return {
        "n": n,
        "d_calc": float(d_calc),
        "d_critical": float(d_critical),
        "p_value": float(p_value),
        "passed": bool(passed),
        "alpha": alpha,
        "details": step_by_step
    }
