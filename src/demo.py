"""
Démonstration sur le réseau réel Euro-Med.

Exemples :
    python src/demo.py                         (Tunis -> Stockholm, latence)
    python src/demo.py Tunis Helsinki
    python src/demo.py Lisbonne Istanbul ospf

Affiche le chemin trouvé par chaque algorithme et enregistre une carte
dans resultats/demo_<source>_<cible>.png
"""

import os
import sys
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from graphe import charger_reseau, heuristique_latence, heuristique_nulle
from dijkstra import dijkstra
from astar import astar
from bidirectionnel import dijkstra_bidirectionnel

RACINE = os.path.join(os.path.dirname(__file__), "..")


def trouver_id(graphe, nom):
    for i, n in graphe.noms.items():
        if n.lower() == nom.lower():
            return i
    raise SystemExit("Ville inconnue : " + nom + "\nVilles : " + ", ".join(graphe.noms.values()))


def dessiner(graphe, resultats, titre, fichier):
    fig, axes = plt.subplots(1, len(resultats), figsize=(5 * len(resultats), 5.5))
    for ax, (nom_algo, chemin, explores) in zip(axes, resultats):
        # tous les liens en gris clair
        for u in graphe.voisins:
            for v, _ in graphe.voisins[u]:
                if u < v:
                    (la1, lo1), (la2, lo2) = graphe.coords[u], graphe.coords[v]
                    ax.plot([lo1, lo2], [la1, la2], color="#cccccc", lw=1, zorder=1)
        # routeurs : orange s'ils ont été explorés, gris sinon
        for u, (la, lo) in graphe.coords.items():
            couleur = "#e8833a" if u in explores else "#999999"
            ax.scatter(lo, la, s=30, color=couleur, zorder=2)
        # chemin trouvé en bleu
        lats = [graphe.coords[u][0] for u in chemin]
        lons = [graphe.coords[u][1] for u in chemin]
        ax.plot(lons, lats, color="#1f5fa8", lw=3, zorder=3)
        for u in (chemin[0], chemin[-1]):
            ax.annotate(graphe.noms[u], (graphe.coords[u][1], graphe.coords[u][0]),
                        xytext=(4, 4), textcoords="offset points", fontsize=9, weight="bold")
        ax.set_title("%s : %d routeurs explorés" % (nom_algo, len(explores)), fontsize=10)
        ax.set_xticks([])
        ax.set_yticks([])
    fig.suptitle(titre)
    fig.tight_layout()
    fig.savefig(fichier, dpi=130)
    plt.close(fig)


def main():
    src_nom = sys.argv[1] if len(sys.argv) > 1 else "Tunis"
    dst_nom = sys.argv[2] if len(sys.argv) > 2 else "Stockholm"
    metrique = sys.argv[3] if len(sys.argv) > 3 else "latence"

    g = charger_reseau(os.path.join(RACINE, "donnees", "euromed_noeuds.csv"),
                       os.path.join(RACINE, "donnees", "euromed_liens.csv"), metrique)
    s, t = trouver_id(g, src_nom), trouver_id(g, dst_nom)
    h = heuristique_latence(g, t) if metrique == "latence" else heuristique_nulle(g, t)
    unite = "ms" if metrique == "latence" else "(coût OSPF)"

    algos = [("Dijkstra", lambda: dijkstra(g, s, t)),
             ("A*", lambda: astar(g, s, t, h)),
             ("Bidirectionnel", lambda: dijkstra_bidirectionnel(g, s, t))]

    print("Réseau Euro-Med :", g.nb_sommets(), "routeurs,", g.nb_aretes, "liens")
    print("Requête :", src_nom, "->", dst_nom, "| métrique :", metrique, "\n")

    resultats = []
    for nom, lancer in algos:
        debut = time.perf_counter()
        d, chemin, stats = lancer()
        duree = (time.perf_counter() - debut) * 1000
        print("%-15s distance = %.2f %s | explorés = %2d | temps = %.3f ms"
              % (nom, d, unite, stats["explores"], duree))
        print("%-15s chemin   = %s\n" % ("", " -> ".join(g.noms[u] for u in chemin)))
        resultats.append((nom, chemin, stats["traites"]))

    fichier = os.path.join(RACINE, "resultats", "demo_%s_%s_%s.png" % (src_nom, dst_nom, metrique))
    dessiner(g, resultats, "%s -> %s (%s)" % (src_nom, dst_nom, metrique), fichier)
    print("Carte enregistrée :", os.path.normpath(fichier))


if __name__ == "__main__":
    main()
