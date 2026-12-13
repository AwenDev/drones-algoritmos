import json
import random
from pathlib import Path

from core.geometry import calcular_distancia, trayecto_permitido
from core.model import ZonaRestringida

ZONAS_DATOS = [
    {"id": "Z1", "vertices": [[15, 15], [30, 15], [30, 30], [15, 30]]},
    {"id": "Z2", "vertices": [[70, 70], [85, 70], [85, 85], [70, 85]]},
    {"id": "Z3", "vertices": [[70, 15], [85, 15], [85, 30], [70, 30]]}
]

NODOS_FIJOS = [
    {"id": "B", "x": 50, "y": 50, "tipo": "base"},
    {"id": "R1", "x": 15, "y": 50, "tipo": "recarga"},
    {"id": "R2", "x": 50, "y": 15, "tipo": "recarga"},
    {"id": "R3", "x": 85, "y": 50, "tipo": "recarga"},
    {"id": "R4", "x": 50, "y": 85, "tipo": "recarga"}
]


def generar_instancia(numero_destinos, semilla=42):
    rng = random.Random(semilla + numero_destinos)
    zonas = [ZonaRestringida(z["id"], z["vertices"]) for z in ZONAS_DATOS]
    nodos = [dict(n) for n in NODOS_FIJOS]

    while len(nodos) < numero_destinos + len(NODOS_FIJOS):
        x, y = rng.randint(5, 95), rng.randint(5, 95)
        dentro = any(
            min(v[0] for v in z.vertices) <= x <= max(v[0] for v in z.vertices)
            and min(v[1] for v in z.vertices) <= y <= max(v[1] for v in z.vertices)
            for z in zonas
        )
        repetido = any(n["x"] == x and n["y"] == y for n in nodos)
        punto = (x, y)
        estaciones_accesibles = [
            (n["x"], n["y"]) for n in NODOS_FIJOS
            if n["tipo"] == "recarga"
            and trayecto_permitido(punto, (n["x"], n["y"]), zonas)
        ]

        if dentro or repetido or not estaciones_accesibles:
            continue

        numero = len(nodos) - len(NODOS_FIJOS) + 1
        nodos.append({
            "id": f"D{numero:02d}", "x": x, "y": y, "tipo": "destino"
        })

    aristas = []
    for origen in nodos:
        for destino in nodos:
            if origen["id"] == destino["id"]:
                continue
            p1 = (origen["x"], origen["y"])
            p2 = (destino["x"], destino["y"])
            if not trayecto_permitido(p1, p2, zonas):
                continue

            distancia = calcular_distancia(p1, p2)
            aristas.append({
                "origen": origen["id"],
                "destino": destino["id"],
                "distancia": round(distancia, 3),
                "riesgo": round(distancia*rng.uniform(0.04, 0.28), 3),
                "consumo": round(distancia*rng.uniform(0.30, 0.42), 3)
            })

    return {
        "nombre": f"mapa_{numero_destinos}",
        "base": "B",
        "capacidad_bateria": 70.0,
        "nodos": nodos,
        "aristas": aristas,
        "zonas_restringidas": ZONAS_DATOS
    }


def main():
    carpeta = Path("instances")
    carpeta.mkdir(exist_ok=True)
    for n in (10, 15, 20, 25):
        datos = generar_instancia(n)
        ruta = carpeta / f"mapa_{n}.json"
        with open(ruta, "w", encoding="utf-8") as archivo:
            json.dump(datos, archivo, indent=2, ensure_ascii=False)
        print(f"{ruta}: {n} destinos, {len(datos['aristas'])} aristas, "
              f"{len(datos['zonas_restringidas'])} zonas no-fly")


if __name__ == "__main__":
    main()
