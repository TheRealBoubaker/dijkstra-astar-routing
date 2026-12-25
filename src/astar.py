"""
Algorithme A* : comme Dijkstra, mais la priorité d'un sommet u est
    f(u) = g(u) + h(u)
avec g(u) = distance connue depuis la source
     h(u) = estimation de la distance restante jusqu'à la cible

Si h est cohérente (h(u) <= poids(u,v) + h(v)), chaque sommet est
traité une seule fois et le chemin trouvé est optimal.

Renvoie : (distance, chemin, stats) comme dijkstra().
"""

from tas import TasBinaire
from graphe import reconstruire_chemin

INFINI = float("inf")


def astar(graphe, source, cible, h):
    g = {source: 0.0}
    parent = {}
    traites = set()

    tas = TasBinaire()
    tas.inserer(h(source), source)     # priorité = g + h = 0 + h(source)
    tas_max = 1

    while not tas.est_vide():
        _, u = tas.extraire_min()

        if u in traites:
            continue
        traites.add(u)

        if u == cible:
            break

        for v, poids in graphe.voisins[u]:
            nouveau_g = g[u] + poids
            if nouveau_g < g.get(v, INFINI):
                g[v] = nouveau_g
                parent[v] = u
                tas.inserer(nouveau_g + h(v), v)

        tas_max = max(tas_max, len(tas))

    stats = {"explores": len(traites), "tas_max": tas_max, "traites": traites}
    distance = g.get(cible, INFINI)
    return distance, reconstruire_chemin(parent, source, cible), stats
