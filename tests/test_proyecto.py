import unittest
from pathlib import Path

from core.model import cargar_instancia
from core.evaluation import construir_ruta, evaluar_ruta, validar_ruta
from core.pareto import domina

RAIZ = Path(__file__).resolve().parents[1]


class PruebasProyecto(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.instancia = cargar_instancia(RAIZ / "instances" / "mapa_10.json")

    def test_carga_instancia(self):
        self.assertEqual(len(self.instancia.obtener_destinos()), 10)
        self.assertEqual(len(self.instancia.obtener_estaciones()), 4)
        self.assertGreaterEqual(len(self.instancia.zonas_restringidas), 3)

    def test_construir_ruta(self):
        ruta = construir_ruta(
            self.instancia, self.instancia.obtener_destinos()
        )
        self.assertIsNotNone(ruta)
        self.assertTrue(validar_ruta(self.instancia, ruta))

    def test_evaluar_ruta(self):
        ruta = construir_ruta(
            self.instancia, self.instancia.obtener_destinos()
        )
        costes = evaluar_ruta(self.instancia, ruta)
        self.assertIn("distancia", costes)
        self.assertIn("riesgo", costes)
        self.assertIn("recargas", costes)

    def test_dominancia(self):
        a = {"distancia": 10, "riesgo": 5, "recargas": 1}
        b = {"distancia": 12, "riesgo": 6, "recargas": 2}
        self.assertTrue(domina(a, b))
        self.assertFalse(domina(b, a))


    def test_tres_algoritmos_encuentran_rutas_factibles(self):
        from exact_bb.branch_bound import branch_and_bound
        from geo_heuristic.geometric import algoritmo_geometrico
        from metaheuristic.simulated_annealing import simulated_annealing

        resultados = [
            branch_and_bound(self.instancia, limite_segundos=0.08, max_estados=1500),
            algoritmo_geometrico(self.instancia),
            simulated_annealing(self.instancia, semilla=7, iteraciones=15)
        ]

        for resultado in resultados:
            self.assertTrue(resultado["soluciones"])
            for solucion in resultado["soluciones"]:
                self.assertTrue(validar_ruta(self.instancia, solucion["ruta"]))



if __name__ == "__main__":
    unittest.main()
