import matplotlib.pyplot as plt
from matplotlib.patches import Polygon


def dibujar_mapa(instancia, ruta=None, titulo=None, guardar=None):
    fig, ax = plt.subplots(figsize=(8, 7))

    for zona in instancia.zonas_restringidas:
        ax.add_patch(Polygon(
            zona.vertices, closed=True, facecolor="red",
            edgecolor="darkred", alpha=0.22
        ))

    estilos = {
        "base": ("purple", "D", "Base"),
        "destino": ("royalblue", "o", "Destino"),
        "recarga": ("seagreen", "s", "Recarga")
    }

    for tipo, (color, marcador, etiqueta) in estilos.items():
        grupo = [n for n in instancia.nodos.values() if n.tipo == tipo]
        ax.scatter([n.x for n in grupo], [n.y for n in grupo],
                   color=color, marker=marcador, s=55, label=etiqueta, zorder=3)
        for nodo in grupo:
            ax.annotate(nodo.id, nodo.coordenadas, xytext=(4, 4),
                        textcoords="offset points", fontsize=8)

    if ruta:
        puntos = [instancia.nodos[n].coordenadas for n in ruta]
        ax.plot([p[0] for p in puntos], [p[1] for p in puntos],
                color="darkorange", linewidth=1.6, label="Ruta", zorder=2)

    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.set_aspect("equal")
    ax.set_xlabel("Coordenada X")
    ax.set_ylabel("Coordenada Y")
    ax.set_title(titulo or instancia.nombre)
    ax.grid(alpha=0.2)
    ax.legend()
    fig.tight_layout()

    if guardar:
        fig.savefig(guardar, dpi=160)
    else:
        plt.show()
    plt.close(fig)
