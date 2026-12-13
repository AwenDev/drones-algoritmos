import argparse

from core.model import cargar_instancia
from core.pareto import filtrar_pareto
from exact_bb.branch_bound import branch_and_bound
from geo_heuristic.geometric import algoritmo_geometrico
from metaheuristic.simulated_annealing import simulated_annealing


def mostrar_resultados(nombre, resultado):
    print(f"\n{nombre}")
    print("-" * len(nombre))
    print("Soluciones no dominadas:", len(resultado["soluciones"]))
    for i, solucion in enumerate(resultado["soluciones"], 1):
        print(f"{i}. Ruta: {' -> '.join(solucion['ruta'])}")
        print("   Costes:", solucion["costes"])
    for clave in ("explorados", "podados", "completo"):
        if clave in resultado:
            print(f"{clave}: {resultado[clave]}")


def main():
    parser = argparse.ArgumentParser(
        description="Planificación multiobjetivo de rutas de drones."
    )
    parser.add_argument("instancia", help="Archivo JSON de la instancia")
    parser.add_argument(
        "--algoritmo",
        choices=("todos", "bb", "geometrico", "sa"),
        default="todos"
    )
    parser.add_argument("--dibujar", action="store_true")
    args = parser.parse_args()

    instancia = cargar_instancia(args.instancia)
    print("Instancia:", instancia.nombre)
    print("Destinos:", len(instancia.obtener_destinos()))
    print("Estaciones:", len(instancia.obtener_estaciones()))
    print("Zonas no-fly:", len(instancia.zonas_restringidas))

    soluciones = []

    if args.algoritmo in ("todos", "bb"):
        resultado = branch_and_bound(instancia)
        mostrar_resultados("Branch and Bound", resultado)
        soluciones.extend(resultado["soluciones"])

    if args.algoritmo in ("todos", "geometrico"):
        resultado = algoritmo_geometrico(instancia)
        mostrar_resultados("Algoritmo geométrico", resultado)
        soluciones.extend(resultado["soluciones"])

    if args.algoritmo in ("todos", "sa"):
        resultado = simulated_annealing(instancia)
        mostrar_resultados("Simulated Annealing", resultado)
        soluciones.extend(resultado["soluciones"])

    frente = filtrar_pareto(soluciones)
    print("\nFrontera conjunta de Pareto:", len(frente), "soluciones")

    if args.dibujar and frente:
        from visualizacion import dibujar_mapa
        dibujar_mapa(instancia, frente[0]["ruta"])


if __name__ == "__main__":
    main()
