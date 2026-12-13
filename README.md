# Actividad 2 – Planificación de rutas de drones

Proyecto Python para comparar tres formas de resolver un problema de rutas multiobjetivo en un mapa urbano.

## Objetivos y restricciones

La ruta debe salir de la base y volver a ella, visitar cada destino una sola vez y evitar las zonas no-fly.

Se comparan tres objetivos: distancia total, riesgo acumulado y número de paradas de recarga. El consumo de batería se utiliza como restricción de viabilidad. Al llegar a una estación, la batería se considera completamente cargada.

## Estructura

- `core/`: modelo, geometría, evaluación de rutas y Pareto.
- `exact_bb/`: búsqueda Branch and Bound.
- `geo_heuristic/`: construcción geométrica voraz.
- `metaheuristic/`: Simulated Annealing.
- `instances/`: cuatro mapas JSON.
- `tests/`: pruebas automáticas.
- `resultados/`: CSV y gráficas de los experimentos.

## Requisitos

Python 3.10 o superior.

```bash
python -m pip install -r requirements.txt
```


## Ejecutar con un único comando

El proyecto acepta el archivo de instancia JSON como argumento.

Con `make`:

```bash
make run
make run INSTANCE=instances/mapa_15.json
```

Si no se indica `INSTANCE`, se utiliza `instances/mapa_10.json`.

Con Poetry (después de instalar las dependencias una primera vez):

```bash
poetry install
poetry run python main.py instances/mapa_10.json
```

En Windows también se puede ejecutar directamente desde PowerShell:

```powershell
python main.py instances/mapa_10.json
```

## Ejecutar una instancia

```bash
python main.py instances/mapa_10.json
```

También se puede ejecutar un solo algoritmo:

```bash
python main.py instances/mapa_10.json --algoritmo bb
python main.py instances/mapa_10.json --algoritmo geometrico
python main.py instances/mapa_10.json --algoritmo sa
```

Para dibujar una ruta:

```bash
python main.py instances/mapa_10.json --algoritmo todos --dibujar
```

## Generar instancias

```bash
python generar_instancias.py
```

Se generan mapas con 10, 15, 20 y 25 destinos, y tres polígonos no-fly.

## Pruebas

```bash
python -m unittest discover -s tests -v
```

## Experimentos

```bash
python experiments.py
```

Se realizan cinco réplicas por algoritmo e instancia. Se guardan tiempos medios, pico de memoria, tamaño de la frontera aproximada, hipervolumen y diversidad. También se generan las tres gráficas solicitadas.

Branch and Bound utiliza cotas inferiores independientes: suma el menor coste de entrada de cada destino pendiente y de la base, por separado para distancia y riesgo. Explora todas las aristas factibles, incluyendo varias recargas consecutivas sin repetir estación en un mismo tramo. El límite experimental es común a los cuatro tamaños: 30 000 estados o 5 segundos por réplica. Una búsqueda que alcanza el límite se registra como incompleta.

El algoritmo geométrico utiliza una selección voraz de destinos visibles y un máximo de una recarga por tramo. Simulated Annealing parte de las soluciones geométricas, modifica el orden de entregas mediante intercambios e inversiones, y conserva las soluciones no dominadas. Utiliza tres combinaciones de pesos y 60 iteraciones por combinación en los experimentos. Branch and Bound también utiliza el frente geométrico como solución inicial para mejorar la poda. El coste de esta inicialización se incluye en el tiempo y memoria de los dos métodos.

El tiempo se mide con `perf_counter` y la memoria pico de asignaciones Python con `tracemalloc`, durante la misma ejecución. Los resultados se guardan en la carpeta `resultados` al ejecutar los experimentos.

## Interpretación de resultados

El riesgo y el consumo de batería de las instancias son datos sintéticos generados con semilla fija. Por tanto, las conclusiones se refieren a estos mapas de prueba y no a vuelos reales.

El hipervolumen se calcula en tres dimensiones (distancia, riesgo y recargas), con un punto de referencia común para los tres algoritmos dentro de cada tamaño. La diversidad es la distancia euclídea media entre los puntos de la frontera, tras normalizar los objetivos.

En Branch and Bound se informa si la búsqueda termina o si alcanza el límite de estados. Una ejecución interrumpida proporciona soluciones no dominadas encontradas hasta ese momento, pero no demuestra que la frontera completa sea óptima.
