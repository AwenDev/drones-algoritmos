from core.evaluation import OBJETIVOS

def domina(a, b):
    return (all(a[k] <= b[k] for k in OBJETIVOS)
            and any(a[k] < b[k] for k in OBJETIVOS))

def agregar_no_dominada(frente, solucion):
    costes = solucion["costes"]
    if any(all(s["costes"][k] == costes[k] for k in OBJETIVOS) for s in frente):
        return
    if any(domina(s["costes"], costes) for s in frente):
        return
    frente[:] = [s for s in frente if not domina(costes, s["costes"])]
    frente.append(solucion)

def filtrar_pareto(soluciones):
    frente = []
    for solucion in soluciones:
        agregar_no_dominada(frente, solucion)
    return frente

def diversidad(frente, referencia):
    if len(frente) < 2:
        return 0.0
    puntos = []
    for s in frente:
        c = s["costes"]
        puntos.append((c["distancia"]/referencia[0],
                       c["riesgo"]/referencia[1],
                       c["recargas"]/referencia[2]))
    total = 0.0
    pares = 0
    for i in range(len(puntos)):
        for j in range(i + 1, len(puntos)):
            total += sum((puntos[i][k]-puntos[j][k])**2 for k in range(3))**0.5
            pares += 1
    return total / pares

def hipervolumen(frente, referencia):
    puntos = []
    for s in frente:
        c = s["costes"]
        p = (c["distancia"], c["riesgo"], float(c["recargas"]))
        if all(p[i] < referencia[i] for i in range(3)):
            puntos.append(p)
    if not puntos:
        return 0.0

    xs = sorted({0.0, referencia[0]} | {p[0] for p in puntos})
    volumen = 0.0
    for x0, x1 in zip(xs, xs[1:]):
        activos = [p for p in puntos if p[0] <= x0]
        if not activos:
            continue
        ys = sorted({0.0, referencia[1]} | {p[1] for p in activos})
        area = 0.0
        for y0, y1 in zip(ys, ys[1:]):
            zs = [p[2] for p in activos if p[1] <= y0]
            if zs:
                area += (y1-y0) * max(0.0, referencia[2]-min(zs))
        volumen += (x1-x0) * area
    return volumen
