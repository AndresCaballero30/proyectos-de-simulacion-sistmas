import numpy as np
import random

# Constantes de Estado
SANA = 0
INFECTADA = 1
RECUPERADA = 2
FALLECIDA = 3
VACIA = 4

class CovidSimulation:
    def __init__(self, width=50, height=50, initial_infected=5, 
                 transmission_prob=0.3, recovery_time=14, 
                 mortality_prob=0.02, loss_immunity_prob=0.0, 
                 density=0.8, mobility_prob=0.2, 
                 mask_efficiency=0.5, masks_active=False,
                 vaccination_rate=0.0, vaccination_active=False,
                 mode="matriz"): # "matriz" o "fila"
        
        self.mode = mode
        self.width = width
        self.height = 1 if mode == "fila" else height
        self.initial_infected = initial_infected
        self.transmission_prob = transmission_prob
        self.recovery_time = recovery_time
        self.mortality_prob = mortality_prob
        self.loss_immunity_prob = loss_immunity_prob
        self.density = density
        self.mobility_prob = mobility_prob
        
        # Parámetros de intervención
        self.mask_efficiency = mask_efficiency
        self.masks_active = masks_active
        self.vaccination_rate = vaccination_rate  # Porcentaje de susceptibles vacunados por día
        self.vaccination_active = vaccination_active
        
        self.grid = np.full((self.height, self.width), VACIA, dtype=int)
        self.days_infected = np.zeros((self.height, self.width), dtype=int)
        
        self.day = 0
        self.history = {
            'days': [],
            'sanas': [],
            'infectadas': [],
            'recuperadas': [],
            'fallecidas': []
        }
        
        self.reset()

    def reset(self):
        self.grid.fill(VACIA)
        self.days_infected.fill(0)
        self.day = 0
        self.history = {
            'days': [],
            'sanas': [],
            'infectadas': [],
            'recuperadas': [],
            'fallecidas': []
        }
        
        # Colocar personas según la densidad
        total_cells = self.width * self.height
        num_people = int(total_cells * self.density)
        
        if num_people < self.initial_infected:
            num_people = self.initial_infected
            
        indices = np.random.choice(total_cells, num_people, replace=False)
        rows = indices // self.width
        cols = indices % self.width
        
        self.grid[rows, cols] = SANA
        
        # Infectar iniciales
        infected_indices = np.random.choice(num_people, min(self.initial_infected, num_people), replace=False)
        inf_rows = rows[infected_indices]
        inf_cols = cols[infected_indices]
        
        self.grid[inf_rows, inf_cols] = INFECTADA
        self.days_infected[inf_rows, inf_cols] = 1
        
        self.record_history()

    def record_history(self):
        sanas = np.sum(self.grid == SANA)
        infectadas = np.sum(self.grid == INFECTADA)
        recuperadas = np.sum(self.grid == RECUPERADA)
        fallecidas = np.sum(self.grid == FALLECIDA)
        
        self.history['days'].append(self.day)
        self.history['sanas'].append(sanas)
        self.history['infectadas'].append(infectadas)
        self.history['recuperadas'].append(recuperadas)
        self.history['fallecidas'].append(fallecidas)

    def step(self):
        """Avanza la simulación un paso de tiempo (un día)."""
        self.day += 1
        new_grid = self.grid.copy()
        new_days = self.days_infected.copy()
        
        # Vecinos según el modo
        if self.mode == "fila":
            vecindario_mov = [(0, -1), (0, 1)]  # Solo izquierda y derecha
            vecindario_cont = [(0, -1), (0, 1)]
        else:
            # 8 vecinos para matriz
            vecindario_mov = []
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    if dr == 0 and dc == 0:
                        continue
                    vecindario_mov.append((dr, dc))
            vecindario_cont = vecindario_mov
        
        # 1. Movilidad (las personas vivas cambian de posición con celdas vacías)
        if self.mobility_prob > 0:
            # Encontrar celdas con personas
            people_coords = np.argwhere((self.grid == SANA) | (self.grid == INFECTADA) | (self.grid == RECUPERADA))
            np.random.shuffle(people_coords)
            
            for r, c in people_coords:
                if np.random.random() < self.mobility_prob:
                    # Encontrar vecinos vacíos
                    empty_neighbors = []
                    if self.mode == "fila":
                        # En fila, r siempre es 0
                        for dc in [-1, 1]:
                            nc = c + dc
                            if 0 <= nc < self.width:
                                if new_grid[0, nc] == VACIA:
                                    empty_neighbors.append((0, nc))
                    else:
                        for dr, dc in vecindario_mov:
                            nr, nc = r + dr, c + dc
                            if 0 <= nr < self.height and 0 <= nc < self.width:
                                if new_grid[nr, nc] == VACIA:
                                    empty_neighbors.append((nr, nc))
                                    
                    if empty_neighbors:
                        # Moverse a un vecino vacío aleatorio
                        nr, nc = random.choice(empty_neighbors)
                        new_grid[nr, nc] = new_grid[r, c]
                        new_days[nr, nc] = new_days[r, c]
                        new_grid[r, c] = VACIA
                        new_days[r, c] = 0
            
            # Actualizar grid temporal para la lógica de infección/recuperación
            self.grid = new_grid.copy()
            self.days_infected = new_days.copy()
            
        # 2. Transición de estados (Infección, Recuperación, Muerte, Inmunidad)
        t_prob = self.transmission_prob
        if self.masks_active:
            t_prob *= (1.0 - self.mask_efficiency)
            
        # Probabilidad diaria de fallecimiento
        # Si p_mort es la prob total, 1 - p_mort es la prob de sobrevivir T días.
        # (1 - p_diaria)^T = 1 - p_mort => p_diaria = 1 - (1 - p_mort)^(1/T)
        if self.recovery_time > 0 and self.mortality_prob > 0:
            daily_mortality = 1.0 - (1.0 - self.mortality_prob) ** (1.0 / self.recovery_time)
        else:
            daily_mortality = 0.0

        for r in range(self.height):
            for c in range(self.width):
                state = self.grid[r, c]
                
                if state == SANA:
                    # Contar vecinos infectados
                    infected_neighbors = 0
                    if self.mode == "fila":
                        for dc in [-1, 1]:
                            nc = c + dc
                            if 0 <= nc < self.width:
                                if self.grid[0, nc] == INFECTADA:
                                    infected_neighbors += 1
                    else:
                        for dr, dc in vecindario_cont:
                            nr, nc = r + dr, c + dc
                            if 0 <= nr < self.height and 0 <= nc < self.width:
                                if self.grid[nr, nc] == INFECTADA:
                                    infected_neighbors += 1
                                    
                    if infected_neighbors > 0:
                        # Probabilidad de infectarse: 1 - (1 - p)^k
                        p_inf = 1.0 - (1.0 - t_prob) ** infected_neighbors
                        if np.random.random() < p_inf:
                            new_grid[r, c] = INFECTADA
                            new_days[r, c] = 1
                            
                elif state == INFECTADA:
                    days = self.days_infected[r, c]
                    
                    # Decidir si fallece hoy
                    if np.random.random() < daily_mortality:
                        new_grid[r, c] = FALLECIDA
                        new_days[r, c] = 0
                    # Decidir si se recupera
                    elif days >= self.recovery_time:
                        new_grid[r, c] = RECUPERADA
                        new_days[r, c] = 0
                    else:
                        new_days[r, c] = days + 1
                        
                elif state == RECUPERADA:
                    # Decidir si pierde la inmunidad
                    if self.loss_immunity_prob > 0 and np.random.random() < self.loss_immunity_prob:
                        new_grid[r, c] = SANA
                        new_days[r, c] = 0
                        
        # 3. Vacunación (Vacunar a personas sanas)
        if self.vaccination_active and self.vaccination_rate > 0:
            sanas_indices = np.argwhere(new_grid == SANA)
            if len(sanas_indices) > 0:
                num_to_vaccinate = int(len(sanas_indices) * self.vaccination_rate)
                # Al menos vacunar a 1 si el porcentaje es mayor que 0 y hay sanos
                if num_to_vaccinate == 0 and self.vaccination_rate > 0:
                    num_to_vaccinate = 1
                num_to_vaccinate = min(num_to_vaccinate, len(sanas_indices))
                
                # Seleccionar personas sanas al azar
                vaccinate_coords = sanas_indices[np.random.choice(len(sanas_indices), num_to_vaccinate, replace=False)]
                for r_vac, c_vac in vaccinate_coords:
                    new_grid[r_vac, c_vac] = RECUPERADA
                    
        self.grid = new_grid
        self.days_infected = new_days
        self.record_history()
        
    def get_stats(self):
        sanas = np.sum(self.grid == SANA)
        infectadas = np.sum(self.grid == INFECTADA)
        recuperadas = np.sum(self.grid == RECUPERADA)
        fallecidas = np.sum(self.grid == FALLECIDA)
        total = sanas + infectadas + recuperadas + fallecidas
        
        return {
            'sanas': sanas,
            'infectadas': infectadas,
            'recuperadas': recuperadas,
            'fallecidas': fallecidas,
            'total_poblacion': total,
            'dia': self.day
        }
