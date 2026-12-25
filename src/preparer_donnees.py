"""
Prépare tous les jeux de tests du dossier donnees/ :
    1. les liens du réseau réel "Euro-Med" (34 villes, inspiré du réseau GÉANT)
    2. les réseaux synthétiques de 250 à 16 000 routeurs

Lancer une seule fois :  python src/preparer_donnees.py
"""

import csv
import os
import random

from graphe import distance_haversine
from generateur import generer_reseau, ecrire_csv

DOSSIER = os.path.join(os.path.dirname(__file__), "..", "donnees")
TAILLES = [250, 500, 1000, 2000, 4000, 8000, 16000]

# Liens fibre du réseau Euro-Med : (ville 1, ville 2, débit en Gbit/s)
LIENS_EUROMED = [
    (0, 1, 40), (0, 3, 100), (0, 6, 100),                      # Tunis
    (1, 6, 100), (1, 7, 40), (1, 2, 40),                       # Alger
    (2, 9, 40), (2, 8, 10),                                    # Casablanca
    (3, 4, 100), (3, 30, 40),                                  # Palerme
    (4, 5, 400), (4, 29, 40),                                  # Rome
    (5, 13, 100), (5, 6, 100), (5, 12, 40),                    # Milan
    (6, 10, 400), (6, 7, 100),                                 # Marseille
    (7, 8, 100), (8, 9, 100), (8, 11, 100), (9, 17, 40),       # Espagne, Portugal
    (10, 11, 400), (10, 12, 100), (12, 13, 100), (13, 14, 400),
    (11, 15, 100), (11, 17, 400), (11, 14, 400),
    (15, 16, 100), (16, 17, 400), (16, 19, 100), (16, 14, 400),
    (17, 18, 100),
    (14, 26, 100), (14, 19, 100),
    (19, 20, 100), (19, 21, 100),
    (20, 25, 100), (20, 26, 40),
    (21, 22, 40), (21, 23, 100), (22, 23, 40), (23, 24, 100),
    (25, 24, 10), (25, 28, 40),
    (26, 27, 100), (27, 28, 100), (27, 29, 40),
    (28, 32, 40), (32, 31, 40), (31, 30, 40), (31, 33, 40),
    (32, 33, 10), (30, 33, 40),
]


def preparer_euromed():
    coords = {}
    with open(os.path.join(DOSSIER, "euromed_noeuds.csv"), encoding="utf-8") as f:
        for ligne in csv.DictReader(f):
            coords[int(ligne["id"])] = (float(ligne["lat"]), float(ligne["lon"]))

    rng = random.Random(42)
    liens = []
    for u, v, debit in LIENS_EUROMED:
        vol = distance_haversine(*coords[u], *coords[v])
        liens.append({"u": u, "v": v,
                      "longueur_fibre_km": round(vol * rng.uniform(1.15, 1.4), 2),
                      "debit_gbps": debit})

    with open(os.path.join(DOSSIER, "euromed_liens.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["u", "v", "longueur_fibre_km", "debit_gbps"])
        w.writeheader()
        w.writerows(liens)
    print("Euro-Med :", len(coords), "routeurs,", len(liens), "liens")


def preparer_synthetiques():
    for n in TAILLES:
        noeuds, liens = generer_reseau(n, k=3, graine=n)
        ecrire_csv(noeuds, liens,
                   os.path.join(DOSSIER, "synth_%d_noeuds.csv" % n),
                   os.path.join(DOSSIER, "synth_%d_liens.csv" % n))
        print("Synthétique :", n, "routeurs,", len(liens), "liens")


if __name__ == "__main__":
    preparer_euromed()
    preparer_synthetiques()
