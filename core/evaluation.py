from core.geometry import trayecto_permitido

OBJETIVOS = ("distancia", "riesgo", "recargas")

def _minimo_consumo_a_recarga(instancia, nodo):
    consumos = [
        e.consumo for estacion in instancia.obtener_estaciones()
        if (e := instancia.obtener_arista(nodo, estacion)) is not None
    ]
    return min(consumos, default=float("inf"))


def opciones_tramo(instancia, origen, destino, bateria_actual):
    """
    Devuelve las alternativas factibles para llegar a un destino:
    vuelo directo o vuelo pasando por una estación de recarga.
    Cada alternativa contiene nodos intermedios, batería final,
    distancia, riesgo y número de recargas.
    """
    capacidad = instancia.capacidad_bateria
    opciones = []
    directa = instancia.obtener_arista(origen, destino)

    if directa is not None and directa.consumo <= bateria_actual + 1e-9:
        bateria_final = bateria_actual - directa.consumo
        reserva = 0.0 if destino == instancia.base else _minimo_consumo_a_recarga(instancia, destino)
        if destino == instancia.base or bateria_final + 1e-9 >= reserva:
            opciones.append((
                [destino], bateria_final, directa.distancia,
                directa.riesgo, 0
            ))

    for estacion in instancia.obtener_estaciones():
        if estacion in (origen, destino):
            continue
        primera = instancia.obtener_arista(origen, estacion)
        segunda = instancia.obtener_arista(estacion, destino)

        if primera is None or segunda is None:
            continue
        if primera.consumo > bateria_actual + 1e-9:
            continue
        if segunda.consumo > capacidad + 1e-9:
            continue

        bateria_final = capacidad - segunda.consumo
        reserva = 0.0 if destino == instancia.base else _minimo_consumo_a_recarga(instancia, destino)
        if destino != instancia.base and bateria_final + 1e-9 < reserva:
            continue

        opciones.append((
            [estacion, destino], bateria_final,
            primera.distancia + segunda.distancia,
            primera.riesgo + segunda.riesgo, 1
        ))

    opciones.sort(key=lambda x: (
        x[2] + 0.25*x[3] + 8*x[4], x[2], x[3], tuple(x[0])
    ))
    return opciones


def buscar_tramo(instancia, origen, destino, bateria_actual):
    opciones = opciones_tramo(instancia, origen, destino, bateria_actual)
    if not opciones:
        return None
    nodos, bateria, _, _, _ = opciones[0]
    return nodos, bateria

def validar_ruta(instancia, ruta):
    if not ruta or len(ruta) < 2 or ruta[0] != instancia.base or ruta[-1] != instancia.base:
        return False
    if any(n not in instancia.nodos for n in ruta):
        return False
    if instancia.base in ruta[1:-1]:
        return False
    visitados = sorted(n for n in ruta if n in instancia.obtener_destinos())
    if visitados != instancia.obtener_destinos():
        return False

    bateria = instancia.capacidad_bateria
    for origen, destino in zip(ruta, ruta[1:]):
        arista = instancia.obtener_arista(origen, destino)
        if arista is None or arista.consumo > bateria + 1e-9:
            return False
        p1 = instancia.nodos[origen].coordenadas
        p2 = instancia.nodos[destino].coordenadas
        if not trayecto_permitido(p1, p2, instancia.zonas_restringidas):
            return False
        bateria -= arista.consumo
        if instancia.nodos[destino].tipo == "recarga":
            bateria = instancia.capacidad_bateria
    return True

def construir_ruta(instancia, orden_destinos):
    destinos = instancia.obtener_destinos()
    if len(orden_destinos) != len(destinos) or set(orden_destinos) != set(destinos):
        return None

    ruta = [instancia.base]
    actual = instancia.base
    bateria = instancia.capacidad_bateria

    for destino in list(orden_destinos) + [instancia.base]:
        tramo = buscar_tramo(instancia, actual, destino, bateria)
        if tramo is None:
            return None
        nodos_tramo, bateria = tramo
        ruta.extend(nodos_tramo)
        actual = destino

    return ruta if validar_ruta(instancia, ruta) else None

def evaluar_ruta(instancia, ruta):
    if not validar_ruta(instancia, ruta):
        return None
    distancia = riesgo = consumo = 0.0
    recargas = 0
    for origen, destino in zip(ruta, ruta[1:]):
        e = instancia.obtener_arista(origen, destino)
        distancia += e.distancia
        riesgo += e.riesgo
        consumo += e.consumo
        if instancia.nodos[destino].tipo == "recarga":
            recargas += 1
    return {
        "distancia": round(distancia, 6),
        "riesgo": round(riesgo, 6),
        "recargas": recargas,
        "consumo": round(consumo, 6)
    }
