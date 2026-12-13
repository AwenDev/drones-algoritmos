import math

EPSILON = 1e-9

def calcular_distancia(p1, p2):
    return math.hypot(p2[0] - p1[0], p2[1] - p1[1])

def orientacion(a, b, c):
    return ((b[0] - a[0]) * (c[1] - a[1])
            - (b[1] - a[1]) * (c[0] - a[0]))

def punto_en_segmento(p, a, b):
    if abs(orientacion(a, b, p)) > EPSILON:
        return False
    return (min(a[0], b[0]) - EPSILON <= p[0] <= max(a[0], b[0]) + EPSILON
            and min(a[1], b[1]) - EPSILON <= p[1] <= max(a[1], b[1]) + EPSILON)

def segmentos_intersectan(a, b, c, d):
    o1, o2 = orientacion(a, b, c), orientacion(a, b, d)
    o3, o4 = orientacion(c, d, a), orientacion(c, d, b)
    if (((o1 > EPSILON and o2 < -EPSILON) or (o1 < -EPSILON and o2 > EPSILON))
            and ((o3 > EPSILON and o4 < -EPSILON) or (o3 < -EPSILON and o4 > EPSILON))):
        return True
    return ((abs(o1) <= EPSILON and punto_en_segmento(c, a, b))
            or (abs(o2) <= EPSILON and punto_en_segmento(d, a, b))
            or (abs(o3) <= EPSILON and punto_en_segmento(a, c, d))
            or (abs(o4) <= EPSILON and punto_en_segmento(b, c, d)))

def punto_en_poligono(punto, vertices):
    x, y = punto
    dentro = False
    for i, a in enumerate(vertices):
        b = vertices[(i + 1) % len(vertices)]
        if punto_en_segmento(punto, a, b):
            return True
        if (a[1] > y) != (b[1] > y):
            corte_x = a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1])
            if x < corte_x:
                dentro = not dentro
    return dentro

def segmento_intersecta_poligono(origen, destino, vertices):
    if punto_en_poligono(origen, vertices) or punto_en_poligono(destino, vertices):
        return True
    for i, a in enumerate(vertices):
        b = vertices[(i + 1) % len(vertices)]
        if segmentos_intersectan(origen, destino, a, b):
            return True
    return False

def trayecto_permitido(origen, destino, zonas):
    return not any(segmento_intersecta_poligono(origen, destino, z.vertices) for z in zonas)
