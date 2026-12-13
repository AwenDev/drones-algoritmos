import csv
import statistics
import time
import tracemalloc
from pathlib import Path

import matplotlib.pyplot as plt

from core.model import cargar_instancia
from core.pareto import filtrar_pareto, hipervolumen, diversidad
from exact_bb.branch_bound import branch_and_bound
from geo_heuristic.geometric import algoritmo_geometrico
from metaheuristic.simulated_annealing import simulated_annealing


REPLICAS = 5
TAMANOS = (10, 15, 20, 25)


def medir(funcion):
    tracemalloc.start()
    inicio = time.perf_counter()
    resultado = funcion()
    tiempo = time.perf_counter() - inicio
    _, pico = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return resultado, tiempo, pico / 1024


def referencia_comun(soluciones):
    if not soluciones:
        return (1.0, 1.0, 1.0)
    return tuple(
        max(s["costes"][k] for s in soluciones) * 1.1 + 1.0
        for k in ("distancia", "riesgo", "recargas")
    )


def crear_graficas(registros, carpeta):
    algoritmos = ["Branch and Bound", "Geométrico", "Simulated Annealing"]
    tamanos = list(TAMANOS)

    plt.figure(figsize=(7, 5))
    for nombre in algoritmos:
        filas = [r for r in registros if r["algoritmo"] == nombre]
        filas.sort(key=lambda r: r["destinos"])
        plt.plot(
            [r["destinos"] for r in filas],
            [max(r["tiempo_medio_s"], 1e-6) for r in filas],
            marker="o", label=nombre
        )
    plt.yscale("log")
    plt.xlabel("Número de destinos (N)")
    plt.ylabel("Tiempo medio (s, escala logarítmica)")
    plt.title("Tiempo de ejecución frente al tamaño")
    plt.grid(alpha=0.25)
    plt.legend()
    plt.tight_layout()
    plt.savefig(carpeta / "tiempo_vs_n.png", dpi=160)
    plt.close()

    plt.figure(figsize=(8, 5))
    ancho = 0.24
    posiciones = list(range(len(tamanos)))
    for i, nombre in enumerate(algoritmos):
        valores = [
            next(r["hipervolumen"] for r in registros
                 if r["algoritmo"] == nombre and r["destinos"] == n)
            for n in tamanos
        ]
        plt.bar(
            [p + (i - 1) * ancho for p in posiciones],
            valores, width=ancho, label=nombre
        )
    plt.xticks(posiciones, tamanos)
    plt.xlabel("Número de destinos (N)")
    plt.ylabel("Hipervolumen")
    plt.title("Hipervolumen de las aproximaciones de Pareto")
    plt.legend()
    plt.tight_layout()
    plt.savefig(carpeta / "hipervolumen.png", dpi=160)
    plt.close()

    plt.figure(figsize=(8, 5))
    for nombre in algoritmos:
        valores = [
            next(r["diversidad"] for r in registros
                 if r["algoritmo"] == nombre and r["destinos"] == n)
            for n in tamanos
        ]
        plt.plot(tamanos, valores, marker="o", label=nombre)
    plt.xlabel("Número de destinos (N)")
    plt.ylabel("Distancia media normalizada")
    plt.title("Diversidad de la frontera de Pareto")
    plt.grid(alpha=0.25)
    plt.legend()
    plt.tight_layout()
    plt.savefig(carpeta / "diversidad.png", dpi=160)
    plt.close()


def main():
    carpeta = Path("resultados")
    carpeta.mkdir(exist_ok=True)

    def ejecutar_bb(instancia, semilla):
        return branch_and_bound(instancia, limite_segundos=5.0, max_estados=30000)

    algoritmos = {
        "Branch and Bound": ejecutar_bb,
        "Geométrico": lambda inst, sem: algoritmo_geometrico(inst, sem),
        "Simulated Annealing": lambda inst, sem: simulated_annealing(
            inst, semilla=sem, iteraciones=60
        )
    }

    resumen = []
    detalle = []
    frentes = {}

    for n in TAMANOS:
        instancia = cargar_instancia(f"instances/mapa_{n}.json")
        print(f"\nInstancia con {n} destinos")

        for nombre, algoritmo in algoritmos.items():
            tiempos = []
            memorias = []
            soluciones = []
            completas = []

            for replica in range(REPLICAS):
                semilla = 100 + replica
                resultado, tiempo, memoria = medir(
                    lambda: algoritmo(instancia, semilla)
                )

                tiempos.append(tiempo)
                memorias.append(memoria)
                soluciones.extend(resultado["soluciones"])

                completo = resultado.get("completo", "N/A")
                if completo != "N/A":
                    completas.append(completo)

                detalle.append({
                    "destinos": n,
                    "algoritmo": nombre,
                    "replica": replica + 1,
                    "tiempo_s": tiempo,
                    "memoria_pico_kib": memoria,
                    "soluciones_encontradas": len(resultado["soluciones"]),
                    "busqueda_completa": completo
                })

            frente = filtrar_pareto(soluciones)
            frentes[(n, nombre)] = frente

            resumen.append({
                "destinos": n,
                "algoritmo": nombre,
                "replicas": REPLICAS,
                "tiempo_medio_s": statistics.mean(tiempos),
                "memoria_pico_kib": max(memorias),
                "soluciones_pareto": len(frente),
                "busquedas_bb_completas": sum(completas) if completas else "N/A"
            })

            print(
                f"  {nombre}: {statistics.mean(tiempos):.4f} s, "
                f"pico {max(memorias):.1f} KiB, "
                f"{len(frente)} soluciones no dominadas"
            )

    # Se utiliza una referencia común para comparar los tres algoritmos
    # dentro de cada tamaño de instancia.
    for n in TAMANOS:
        todas = []
        for nombre in algoritmos:
            todas.extend(frentes[(n, nombre)])
        referencia = referencia_comun(todas)

        for fila in resumen:
            if fila["destinos"] != n:
                continue
            frente = frentes[(n, fila["algoritmo"])]
            fila["hipervolumen"] = hipervolumen(frente, referencia)
            fila["diversidad"] = diversidad(frente, referencia)

    campos_resumen = [
        "destinos", "algoritmo", "replicas", "tiempo_medio_s",
        "memoria_pico_kib", "soluciones_pareto",
        "busquedas_bb_completas", "hipervolumen", "diversidad"
    ]
    with open(carpeta / "resumen_experimentos.csv", "w",
              newline="", encoding="utf-8-sig") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=campos_resumen, delimiter=";")
        escritor.writeheader()
        escritor.writerows(resumen)

    campos_detalle = [
        "destinos", "algoritmo", "replica", "tiempo_s",
        "memoria_pico_kib", "soluciones_encontradas", "busqueda_completa"
    ]
    with open(carpeta / "replicas_detalle.csv", "w",
              newline="", encoding="utf-8-sig") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=campos_detalle, delimiter=";")
        escritor.writeheader()
        escritor.writerows(detalle)

    with open(carpeta / "frentes_pareto.csv", "w",
              newline="", encoding="utf-8-sig") as archivo:
        campos = ["destinos", "algoritmo", "ruta", "distancia", "riesgo", "recargas", "consumo"]
        escritor = csv.DictWriter(archivo, fieldnames=campos, delimiter=";")
        escritor.writeheader()
        for (n, nombre), frente in frentes.items():
            for s in frente:
                c = s["costes"]
                escritor.writerow({
                    "destinos": n,
                    "algoritmo": nombre,
                    "ruta": " -> ".join(s["ruta"]),
                    "distancia": c["distancia"],
                    "riesgo": c["riesgo"],
                    "recargas": c["recargas"],
                    "consumo": c["consumo"]
                })

    crear_graficas(resumen, carpeta)
    print("\nExperimentos terminados. Revisa la carpeta resultados/.")


if __name__ == "__main__":
    main()
