import math
import random
from core.evaluation import construir_ruta, evaluar_ruta
from core.pareto import agregar_no_dominada
from geo_heuristic.geometric import algoritmo_geometrico
import time


def simulated_annealing(instancia, semilla=42, iteraciones=450):
    """Búsqueda Simulated Annealing sobre permutaciones de los destinos."""
    inicio = time.perf_counter()
    rng = random.Random(semilla)
    destinos = instancia.obtener_destinos()
    semillas = algoritmo_geometrico(instancia)["soluciones"]
    frente = semillas.copy()
    explorados = 0

    escalas = {
        "distancia": max(1.0, len(destinos)*90.0),
        "riesgo": max(1.0, len(destinos)*25.0),
        "recargas": max(1.0, len(destinos)*0.8)
    }
    pesos = [
        (0.70, 0.20, 0.10),
        (0.20, 0.70, 0.10),
        (0.35, 0.35, 0.30)
    ]

    def valor(costes, peso):
        return (peso[0]*costes["distancia"]/escalas["distancia"]
                + peso[1]*costes["riesgo"]/escalas["riesgo"]
                + peso[2]*costes["recargas"]/escalas["recargas"])

    for peso in pesos:
        if semillas:
            inicial = min(semillas, key=lambda s: valor(s["costes"], peso))
            ruta = inicial["ruta"][:]
            orden = [n for n in ruta if n in destinos]
        else:
            orden = destinos[:]
            rng.shuffle(orden)
            ruta = construir_ruta(instancia, orden)
        if ruta is None:
            continue
        costes = evaluar_ruta(instancia, ruta)
        agregar_no_dominada(frente, {"ruta": ruta[:], "costes": costes.copy()})
        if len(orden) < 2:
            continue
        temperatura = 0.025

        for _ in range(iteraciones):
            explorados += 1
            candidato = orden[:]
            i, j = rng.sample(range(len(candidato)), 2)
            if rng.random() < 0.5:
                candidato[i], candidato[j] = candidato[j], candidato[i]
            else:
                i, j = sorted((i, j))
                candidato[i:j+1] = reversed(candidato[i:j+1])
            nueva_ruta = construir_ruta(instancia, candidato)

            if nueva_ruta is not None:
                nuevos_costes = evaluar_ruta(instancia, nueva_ruta)
                diferencia = valor(nuevos_costes, peso) - valor(costes, peso)

                if diferencia < 0 or rng.random() < math.exp(
                        -diferencia/max(temperatura, 1e-9)):
                    orden, ruta, costes = candidato, nueva_ruta, nuevos_costes

                # Guardamos todo candidato factible, aunque no sea aceptado.
                agregar_no_dominada(frente, {
                    "ruta": nueva_ruta, "costes": nuevos_costes
                })
            temperatura *= 0.97

    return {
        "soluciones": frente,
        "explorados": explorados,
        "tiempo": time.perf_counter()-inicio
    }
