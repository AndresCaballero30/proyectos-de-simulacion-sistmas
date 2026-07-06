import unittest
import numpy as np
from simulation import CovidSimulation, SANA, INFECTADA, RECUPERADA, FALLECIDA, VACIA

class TestCovidSimulation(unittest.TestCase):
    def setUp(self):
        self.sim = CovidSimulation(
            width=10, height=10, 
            initial_infected=2, 
            transmission_prob=0.5, 
            recovery_time=5, 
            mortality_prob=0.1, 
            loss_immunity_prob=0.0,
            density=0.8,
            mobility_prob=0.0
        )

    def test_initial_state(self):
        stats = self.sim.get_stats()
        self.assertEqual(stats['dia'], 0)
        self.assertEqual(stats['infectadas'], 2)
        # Población total = 10 * 10 * 0.8 = 80 personas
        self.assertEqual(stats['total_poblacion'], 80)
        self.assertEqual(stats['sanas'], 78)
        self.assertEqual(stats['recuperadas'], 0)
        self.assertEqual(stats['fallecidas'], 0)

    def test_simulation_step(self):
        # Avanzar un paso y verificar que el día aumente
        self.sim.step()
        stats = self.sim.get_stats()
        self.assertEqual(stats['dia'], 1)
        
    def test_recovery_logic(self):
        # Forzar un entorno donde solo hay un infectado y ver si se recupera después de T días
        self.sim.grid.fill(VACIA)
        self.sim.days_infected.fill(0)
        
        # Un solo individuo infectado
        self.sim.grid[5, 5] = INFECTADA
        self.sim.days_infected[5, 5] = 1
        self.sim.mortality_prob = 0.0  # Sin probabilidad de muerte para garantizar recuperación
        
        # Debe tomar recovery_time - 1 pasos adicionales para curarse (ya lleva 1 día infectado)
        for _ in range(self.sim.recovery_time - 1):
            self.sim.step()
            
        # Al llegar al día de recuperación
        self.sim.step()
        self.assertEqual(self.sim.grid[5, 5], RECUPERADA)

if __name__ == "__main__":
    unittest.main()
