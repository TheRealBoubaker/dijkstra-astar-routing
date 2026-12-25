"""
Expériences : comparaison des trois algorithmes sur des réseaux de taille croissante.

Pour chaque taille n et chaque métrique (latence, OSPF) :
    - on tire 100 requêtes (source, cible) au hasard, les mêmes pour les trois algorithmes
    - on mesure : sommets explorés, temps par requête, taille max du tas
    - on vérifie que les trois algorithmes donnent la même distance

Lancer :  python src/experiences.py
Résultats : resultats/mesures.csv et les courbes resultats/*.png
"""

import csv
import math
import os
import random
import time

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from graphe import charger_reseau, heuristique_latence, heuristique_nulle
from dijkstra import dijkstra
from astar import astar
from bidirectionnel import dijkstra_bidirectionnel
from preparer_donnees import TAILLES

RACINE = os.path.join(os.path.dirname(__file__), "..")
NB_REQUETES = 100
ALGOS = ["Dijkstra", "A*", "Bidirectionnel"]
COULEURS = {"Dijkstra": "#1f5fa8", "A*": "#e8833a", "Bidirectionnel": "#2a9d5c"}


def lancer(algo, g, s, t, metrique):
    if algo == "Dijkstra":
        return dijkstra(g, s, t)
    if algo == "A*":
        h = heuristique_latence(g, t) if metrique == "latence" else heuristique_nulle(g, t)
        return astar(g, s, t, h)
    return dijkstra_bidirectionnel(g, s, t)


def mesurer(n, metrique):
    g = charger_reseau(os.path.join(RACINE, "donnees", "synth_%d_noeuds.csv" % n),
                       os.path.join(RACINE, "donnees", "synth_%d_liens.csv" % n), metrique)
    rng = random.Random(n)
    requetes = [tuple(rng.sample(range(n), 2)) for _ in range(NB_REQUETES)]

    lignes = []
    for algo in ALGOS:
        explores = temps = tas = 0
        for s, t in requetes:
            debut = time.perf_counter()
            d, _, stats = lancer(algo, g, s, t, metrique)
            temps += time.perf_counter() - debut
            explores += stats["explores"]
            tas += stats["tas_max"]
            # vérification : même distance que Dijkstra
            if algo != "Dijkstra":
                assert abs(d - dijkstra(g, s, t)[0]) < 1e-9
        lignes.append({"n": n, "m": g.nb_aretes, "metrique": metrique, "algo": algo,
                       "explores_moyen": round(explores / NB_REQUETES, 1),
                       "temps_ms_moyen": round(temps / NB_REQUETES * 1000, 4),
                       "tas_max_moyen": round(tas / NB_REQUETES, 1)})
        print("n=%6d %-8s %-15s explorés=%8.1f  temps=%8.3f ms"
              % (n, metrique, algo, lignes[-1]["explores_moyen"], lignes[-1]["temps_ms_moyen"]))
    return lignes


def tracer(mesures, metrique, champ, ylabel, fichier, titre, reference=False):
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    for algo in ALGOS:
        pts = [m for m in mesures if m["algo"] == algo and m["metrique"] == metrique]
        ax.plot([p["n"] for p in pts], [p[champ] for p in pts], "o-",
                color=COULEURS[algo], label=algo)
    if reference:
        # courbe théorique n log n, recalée sur le premier point de Dijkstra
        pts = [m for m in mesures if m["algo"] == "Dijkstra" and m["metrique"] == metrique]
        c = pts[0][champ] / (pts[0]["n"] * math.log(pts[0]["n"]))
        ax.plot([p["n"] for p in pts], [c * p["n"] * math.log(p["n"]) for p in pts],
                "--", color="grey", label="théorie : n log n")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("nombre de routeurs n (échelle log)")
    ax.set_ylabel(ylabel)
    ax.set_title(titre)
    ax.grid(True, which="both", alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(RACINE, "resultats", fichier), dpi=130)
    plt.close(fig)


def tracer_gain(mesures, fichier):
    """Rapport explorés(algo) / explorés(Dijkstra), pour les deux métriques."""
    fig, ax = plt.subplots(figsize=(6.4, 4.2))
    styles = {"latence": "-", "ospf": "--"}
    for metrique in ["latence", "ospf"]:
        ref = {m["n"]: m["explores_moyen"] for m in mesures
               if m["algo"] == "Dijkstra" and m["metrique"] == metrique}
        for algo in ["A*", "Bidirectionnel"]:
            pts = [m for m in mesures if m["algo"] == algo and m["metrique"] == metrique]
            ax.plot([p["n"] for p in pts], [p["explores_moyen"] / ref[p["n"]] for p in pts],
                    styles[metrique], marker="o", color=COULEURS[algo],
                    label="%s (%s)" % (algo, metrique))
    ax.axhline(1, color="grey", lw=1)
    ax.set_xscale("log")
    ax.set_ylim(0, 1.1)
    ax.set_xlabel("nombre de routeurs n (échelle log)")
    ax.set_ylabel("explorés / explorés par Dijkstra")
    ax.set_title("Gain par rapport à Dijkstra : latence vs coût OSPF")
    ax.grid(True, alpha=0.3)
    ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(RACINE, "resultats", fichier), dpi=130)
    plt.close(fig)


def main():
    mesures = []
    for metrique in ["latence", "ospf"]:
        for n in TAILLES:
            mesures += mesurer(n, metrique)

    with open(os.path.join(RACINE, "resultats", "mesures.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(mesures[0].keys()))
        w.writeheader()
        w.writerows(mesures)

    tracer(mesures, "latence", "explores_moyen", "routeurs explorés par requête",
           "fig1_explores_latence.png", "Routeurs explorés (métrique latence)")
    tracer(mesures, "latence", "temps_ms_moyen", "temps par requête (ms)",
           "fig2_temps_latence.png", "Temps par requête (métrique latence)", reference=True)
    tracer(mesures, "latence", "tas_max_moyen", "taille maximale du tas",
           "fig3_memoire_latence.png", "Mémoire : taille max du tas (latence)")
    tracer(mesures, "ospf", "temps_ms_moyen", "temps par requête (ms)",
           "fig4_temps_ospf.png", "Temps par requête (métrique coût OSPF)", reference=True)
    tracer_gain(mesures, "fig5_gain_latence_vs_ospf.png")
    print("Terminé : résultats dans le dossier resultats/")


if __name__ == "__main__":
    main()
