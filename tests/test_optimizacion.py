import unittest
from core.model import Nodo, Arista, Instancia
from core.evaluation import evaluar_ruta, OBJETIVOS
from core.pareto import filtrar_pareto, domina
from exact_bb.branch_bound import branch_and_bound
from geo_heuristic.geometric import algoritmo_geometrico
from metaheuristic.simulated_annealing import simulated_annealing


def instancia_pequena():
    nodos = {n: Nodo(n, i, 0, tipo) for i, (n, tipo) in enumerate([
        ('B', 'base'), ('D1', 'destino'), ('D2', 'destino'),
        ('R1', 'recarga'), ('R2', 'recarga')])}
    aristas = {}
    for i, a in enumerate(nodos):
        for j, b in enumerate(nodos):
            if a != b:
                aristas[a,b] = Arista(a,b, abs(i-j)+1, 15-2*abs(i-j), 2)
    return Instancia('pequena', 'B', 5, nodos, aristas, [])


class PruebasOptimizacion(unittest.TestCase):
    def test_bb_contra_enumeracion(self):
        i = instancia_pequena()
        todas = []
        # Enumeración independiente, sin cotas; valida al cerrar la ruta.
        def enumerar(ruta, pendientes, usadas):
            if not pendientes:
                final = ruta + ['B']
                c = evaluar_ruta(i, final)
                if c is not None:
                    todas.append({'ruta': final, 'costes': c})
            for n in pendientes:
                enumerar(ruta+[n], pendientes-{n}, set())
            for r in {'R1','R2'}-usadas:
                enumerar(ruta+[r], pendientes, usadas|{r})
        enumerar(['B'], {'D1','D2'}, set())
        esperado = filtrar_pareto(todas)
        obtenido = branch_and_bound(i)
        self.assertTrue(obtenido['completo'])
        def puntos(frente):
            return {tuple(s['costes'][k] for k in OBJETIVOS) for s in frente}
        self.assertEqual(puntos(esperado), puntos(obtenido['soluciones']))

    def test_dos_recargas_consecutivas_y_regreso(self):
        i = instancia_pequena()
        enlaces = [('B','R1'), ('R1','R2'), ('R2','D1'),
                   ('D1','D2'), ('D2','R2'), ('R2','R1'), ('R1','B')]
        i.aristas = {p: Arista(*p, 1, 1, 1) for p in enlaces}
        i.capacidad_bateria = 3
        resultado = branch_and_bound(i)
        self.assertTrue(resultado['completo'])
        self.assertEqual(resultado['soluciones'][0]['ruta'],
                         ['B','R1','R2','D1','D2','R2','R1','B'])

    def test_sa_conserva_o_mejora_frente_inicial(self):
        i = instancia_pequena()
        geo = algoritmo_geometrico(i)['soluciones']
        self.assertTrue(geo)
        sa = simulated_annealing(i, iteraciones=10)['soluciones']
        for s in geo:
            self.assertTrue(any(domina(t['costes'], s['costes']) or
                all(t['costes'][k] == s['costes'][k] for k in OBJETIVOS) for t in sa))

    def test_limite(self):
        self.assertFalse(branch_and_bound(instancia_pequena(), max_estados=1)['completo'])
