import time
import math
from core.geometry import trayecto_permitido
from core.evaluation import evaluar_ruta
from core.pareto import agregar_no_dominada
from geo_heuristic.geometric import algoritmo_geometrico


def branch_and_bound(instancia, limite_segundos=5.0, max_estados=100000):
    """Ramificación por aristas y poda por cotas inferiores independientes."""
    inicio = time.perf_counter()
    base = instancia.base
    destinos = set(instancia.obtener_destinos())
    estaciones = set(instancia.obtener_estaciones())
    frente = algoritmo_geometrico(instancia)["soluciones"]
    estados = podas = 0
    interrumpido = False

    conexiones = {n: [] for n in instancia.nodos}
    for e in instancia.aristas.values():
        if trayecto_permitido(instancia.nodos[e.origen].coordenadas,
                              instancia.nodos[e.destino].coordenadas,
                              instancia.zonas_restringidas):
            conexiones[e.origen].append(e)
    for lista in conexiones.values():
        lista.sort(key=lambda e: (e.distancia + 0.25*e.riesgo
                                 + 8*(e.destino in estaciones), e.destino))

    # Cada destino pendiente y la base deben recibir al menos una arista.
    # Los mínimos de cada objetivo se calculan de forma independiente.
    min_d = {n: math.inf for n in instancia.nodos}
    min_r = min_d.copy()
    for lista in conexiones.values():
        for e in lista:
            min_d[e.destino] = min(min_d[e.destino], e.distancia)
            min_r[e.destino] = min(min_r[e.destino], e.riesgo)

    def explorar(ruta, pendientes, bateria, distancia, riesgo, recargas, usadas):
        nonlocal estados, podas, interrumpido
        if estados >= max_estados or time.perf_counter()-inicio >= limite_segundos:
            interrumpido = True
            return
        estados += 1
        cota_d = distancia + min_d[base] + sum(min_d[n] for n in pendientes)
        cota_r = riesgo + min_r[base] + sum(min_r[n] for n in pendientes)
        # Margen conservador por redondeo de los costes evaluados.
        if any(s['costes']['distancia'] <= cota_d - 1e-6
               and s['costes']['riesgo'] <= cota_r - 1e-6
               and s['costes']['recargas'] <= recargas for s in frente):
            podas += 1
            return

        for e in conexiones[ruta[-1]]:
            if interrumpido:
                return
            n = e.destino
            if e.consumo > bateria + 1e-9:
                podas += 1
                continue
            if n == base:
                if pendientes:
                    continue
                final = ruta + [n]
                costes = evaluar_ruta(instancia, final)
                if costes is not None:
                    agregar_no_dominada(frente, {'ruta': final, 'costes': costes})
            elif n in pendientes:
                explorar(ruta+[n], pendientes-{n}, bateria-e.consumo,
                         distancia+e.distancia, riesgo+e.riesgo, recargas, set())
            elif n in estaciones and n not in usadas:
                # Repetir una estación sin entregar nada crea un ciclo
                # prescindible: vuelve al mismo nodo con batería completa.
                explorar(ruta+[n], pendientes, instancia.capacidad_bateria,
                         distancia+e.distancia, riesgo+e.riesgo,
                         recargas+1, usadas|{n})

    explorar([base], destinos, instancia.capacidad_bateria, 0, 0, 0, set())
    return {'soluciones': frente, 'tiempo': time.perf_counter()-inicio,
            'explorados': estados, 'podados': podas, 'completo': not interrumpido}
