"""
Algorithme de Dijkstra avec un tas binaire.
C'est le calcul fait par chaque routeur OSPF.

Renvoie : (distance, chemin, stats)
    stats["explores"] = nombre de sommets définitivement traités
    stats["tas_max"]  = taille maximale atteinte par le tas (mémoire)
    stats["traites"]  = ensemble des sommets traités (pour les dessins)
"""

from tas import TasBinaire
from graphe import reconstruire_chemin

INFINI = float("inf")


def dijkstra(graphe, source, cible):
    dist = {source: 0.0}     # meilleure distance connue depuis la source
    parent = {}              # pour reconstruire le chemin à la fin
    traites = set()          # sommets dont la distance est définitive

    tas = TasBinaire()
    tas.inserer(0.0, source)
    tas_max = 1

    while not tas.est_vide():
        d_u, u = tas.extraire_min()

        # Le même sommet peut être plusieurs fois dans le tas
        # (on n'a pas de "diminuer clé") : on ignore les anciennes copies.
        if u in traites:
            continue
        traites.add(u)

        # On s'arrête dès que la cible est traitée : sa distance est exacte.
        if u == cible:
            break

        for v, poids in graphe.voisins[u]:
            nouvelle = d_u + poids
            if nouvelle < dist.get(v, INFINI):
                dist[v] = nouvelle
                parent[v] = u
                tas.inserer(nouvelle, v)

        tas_max = max(tas_max, len(tas))

    stats = {"explores": len(traites), "tas_max": tas_max, "traites": traites}
    distance = dist.get(cible, INFINI)
    return distance, reconstruire_chemin(parent, source, cible), stats
