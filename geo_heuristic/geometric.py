from core.evaluation import buscar_tramo, construir_ruta, evaluar_ruta
from core.pareto import agregar_no_dominada


def algoritmo_geometrico(instancia, semilla=42):
    """Construye rutas voraces con diferentes prioridades de distancia y riesgo."""
    frente = []
    destinos = instancia.obtener_destinos()
    pesos = [(1.0, 0.0), (0.0, 1.0), (0.75, 0.25),
             (0.5, 0.5), (0.25, 0.75), (0.4, 0.6)]

    for peso_d, peso_r in pesos:
        pendientes = set(destinos)
        orden = []
        actual = instancia.base
        bateria = instancia.capacidad_bateria

        while pendientes:
            opciones = []
            for destino in pendientes:
                tramo = buscar_tramo(instancia, actual, destino, bateria)
                if tramo is None:
                    continue
                intermedios, bateria_nueva = tramo
                camino = [actual] + intermedios
                aristas = [instancia.obtener_arista(a, b)
                           for a, b in zip(camino, camino[1:])]
                d = sum(e.distancia for e in aristas)
                r = sum(e.riesgo for e in aristas)
                recargas = sum(1 for n in intermedios
                               if instancia.nodos[n].tipo == "recarga")
                score = peso_d*d + peso_r*r + 8*recargas
                opciones.append((score, destino, bateria_nueva))

            if not opciones:
                break
            opciones.sort(key=lambda x: (x[0], x[1]))
            _, elegido, bateria = opciones[0]
            orden.append(elegido)
            pendientes.remove(elegido)
            actual = elegido

        if not pendientes:
            ruta = construir_ruta(instancia, orden)
            if ruta:
                agregar_no_dominada(frente, {
                    "ruta": ruta, "costes": evaluar_ruta(instancia, ruta)
                })

    return {"soluciones": frente, "explorados": len(pesos), "tiempo": 0.0}
