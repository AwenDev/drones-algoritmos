import json
import math
from dataclasses import dataclass
from core.geometry import trayecto_permitido

@dataclass
class Nodo:
    id: str
    x: float
    y: float
    tipo: str

    @property
    def coordenadas(self):
        return self.x, self.y

@dataclass
class Arista:
    origen: str
    destino: str
    distancia: float
    riesgo: float
    consumo: float

@dataclass
class ZonaRestringida:
    id: str
    vertices: list

@dataclass
class Instancia:
    nombre: str
    base: str
    capacidad_bateria: float
    nodos: dict
    aristas: dict
    zonas_restringidas: list

    def obtener_destinos(self):
        return sorted(n.id for n in self.nodos.values() if n.tipo == "destino")

    def obtener_estaciones(self):
        return sorted(n.id for n in self.nodos.values() if n.tipo == "recarga")

    def obtener_arista(self, origen, destino):
        return self.aristas.get((origen, destino))

def cargar_instancia(ruta_archivo):
    with open(ruta_archivo, "r", encoding="utf-8") as archivo:
        datos = json.load(archivo)

    nodos = {}
    for dato in datos["nodos"]:
        nodo = Nodo(**dato)
        if nodo.id in nodos:
            raise ValueError(f"Nodo duplicado: {nodo.id}")
        if nodo.tipo not in {"base", "destino", "recarga"}:
            raise ValueError(f"Tipo de nodo incorrecto: {nodo.tipo}")
        if not math.isfinite(nodo.x) or not math.isfinite(nodo.y):
            raise ValueError(f"Coordenadas no válidas: {nodo.id}")
        nodos[nodo.id] = nodo

    aristas = {}
    for dato in datos["aristas"]:
        arista = Arista(**dato)
        clave = (arista.origen, arista.destino)
        if clave in aristas:
            raise ValueError(f"Arista duplicada: {clave}")
        if arista.origen not in nodos or arista.destino not in nodos:
            raise ValueError(f"Arista con nodo inexistente: {clave}")
        if arista.origen == arista.destino:
            raise ValueError("No se permiten bucles.")
        if any(not math.isfinite(v) or v < 0 for v in
               (arista.distancia, arista.riesgo, arista.consumo)):
            raise ValueError(f"Pesos no válidos: {clave}")
        aristas[clave] = arista

    zonas = []
    for dato in datos["zonas_restringidas"]:
        if len(dato["vertices"]) < 3:
            raise ValueError(f"Polígono incorrecto: {dato['id']}")
        zonas.append(ZonaRestringida(dato["id"], dato["vertices"]))

    base = datos["base"]
    if base not in nodos or nodos[base].tipo != "base":
        raise ValueError("La base no identifica un nodo de tipo base.")
    if sum(n.tipo == "base" for n in nodos.values()) != 1:
        raise ValueError("Debe existir una única base.")

    capacidad = float(datos["capacidad_bateria"])
    if not math.isfinite(capacidad) or capacidad <= 0:
        raise ValueError("La capacidad de batería debe ser positiva.")

    # Descartamos las aristas que cruzan una zona restringida.
    aristas = {clave: e for clave, e in aristas.items()
               if trayecto_permitido(nodos[e.origen].coordenadas,
                                     nodos[e.destino].coordenadas, zonas)}

    return Instancia(datos["nombre"], base, capacidad, nodos, aristas, zonas)
