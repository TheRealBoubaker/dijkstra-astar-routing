"""
Dijkstra bidirectionnel (bonus).

On lance deux recherches en même temps :
    - une recherche "avant"   depuis la source
    - une recherche "arrière" depuis la cible
(le réseau est non orienté, donc la recherche arrière utilise les mêmes liens)

On garde "meilleur" = la plus courte distance source -> cible trouvée
quand les deux recherches se touchent.

Condition d'arrêt : min(tas avant) + min(tas arrière) >= meilleur.
Aucun chemin non encore vu ne peut alors être plus court.

Renvoie : (distance, chemin, stats) comme dijkstra().
"""

from tas import TasBinaire
from graphe import reconstruire_chemin

INFINI = float("inf")


def dijkstra_bidirectionnel(graphe, source, cible):
    if source == cible:
        return 0.0, [source], {"explores": 1, "tas_max": 1, "traites": {source}}

    # Indice 0 = recherche avant, indice 1 = recherche arrière
    dist = [{source: 0.0}, {cible: 0.0}]
    parent = [{}, {}]
    traites = [set(), set()]
    tas = [TasBinaire(), TasBinaire()]
    tas[0].inserer(0.0, source)
    tas[1].inserer(0.0, cible)
    tas_max = 2

    meilleur = INFINI
    point_rencontre = None

    while not tas[0].est_vide() and not tas[1].est_vide():

        # Condition d'arrêt
        if tas[0].voir_min() + tas[1].voir_min() >= meilleur:
            break

        # On avance la recherche dont le tas a le plus petit minimum
        cote = 0 if tas[0].voir_min() <= tas[1].voir_min() else 1
        autre = 1 - cote

        d_u, u = tas[cote].extraire_min()
        if u in traites[cote]:
            continue
        traites[cote].add(u)

        for v, poids in graphe.voisins[u]:
            nouvelle = d_u + poids
            if nouvelle < dist[cote].get(v, INFINI):
                dist[cote][v] = nouvelle
                parent[cote][v] = u
                tas[cote].inserer(nouvelle, v)

            # Si l'autre recherche a déjà atteint v, on a un chemin complet
            if v in dist[autre]:
                total = dist[cote][v] + dist[autre][v]
                if total < meilleur:
                    meilleur = total
                    point_rencontre = v

        tas_max = max(tas_max, len(tas[0]) + len(tas[1]))

    stats = {"explores": len(traites[0]) + len(traites[1]), "tas_max": tas_max,
             "traites": traites[0] | traites[1]}

    if point_rencontre is None:
        return INFINI, [], stats

    # Chemin = source -> point de rencontre, puis point de rencontre -> cible
    debut = reconstruire_chemin(parent[0], source, point_rencontre)
    fin = reconstruire_chemin(parent[1], cible, point_rencontre)
    fin.reverse()
    chemin = debut + fin[1:]
    return meilleur, chemin, stats
