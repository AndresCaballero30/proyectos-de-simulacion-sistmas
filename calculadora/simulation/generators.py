import math

def mid_squares(seed: int, n: int):
    """
    Genera números pseudoaleatorios usando el método de los Cuadrados Medios.
    Retorna una lista de diccionarios con el paso a paso.
    """
    results = []
    current_val = seed
    k = len(str(seed))
    
    if k < 3:
        raise ValueError("La semilla debe tener al menos 3 o 4 dígitos para obtener mejores resultados.")

    for i in range(1, n + 1):
        squared = current_val ** 2
        squared_str = str(squared).zfill(2 * k) # Asegurar que tenga el doble de dígitos
        
        # Extraer los dígitos centrales
        start_idx = (len(squared_str) - k) // 2
        end_idx = start_idx + k
        middle_digits_str = squared_str[start_idx:end_idx]
        
        next_val = int(middle_digits_str)
        ri = next_val / (10 ** k)
        
        results.append({
            "index": i,
            "xi": current_val,
            "xi_squared": squared,
            "xi_squared_str": squared_str,
            "center": next_val,
            "ri": ri
        })
        current_val = next_val
        
    return results

def linear_congruential(seed: int, a: int, c: int, m: int, n: int):
    """
    Generador Congruencial Lineal (LCG): X_{n+1} = (a * X_n + c) % m
    Retorna una lista de diccionarios con el paso a paso.
    """
    if m <= 0:
        raise ValueError("El módulo (m) debe ser mayor que cero.")
    if a < 0 or c < 0 or seed < 0:
        raise ValueError("La semilla, el multiplicador y la constante aditiva deben ser no negativos.")
        
    results = []
    current_val = seed
    
    for i in range(1, n + 1):
        operation = (a * current_val) + c
        next_val = operation % m
        ri = next_val / m
        
        results.append({
            "index": i,
            "xi": current_val,
            "operation": f"({a} * {current_val}) + {c} = {operation}",
            "xi_next": next_val,
            "ri": ri
        })
        current_val = next_val
        
    return results

def multiplicative_congruential(seed: int, a: int, m: int, n: int):
    """
    Generador Congruencial Multiplicativo: X_{n+1} = (a * X_n) % m
    Equivale al LCG con c = 0.
    """
    return linear_congruential(seed, a, 0, m, n)
