"""
Génération de réseaux synthétiques de taille croissante.

Modèle utilisé (simple et proche d'un réseau d'opérateur) :
    1. On place n routeurs au hasard sur une zone (Europe + Afrique du Nord).
    2. Chaque routeur est relié au plus proche des routeurs déjà placés
       -> le réseau est forcément connexe.
    3. Chaque routeur est aussi relié à ses k plus proches voisins.
    4. La fibre ne suit pas la ligne droite : longueur = vol d'oiseau x détour
       (détour tiré au hasard entre 1,1 et 1,6).
    5. Chaque lien a un débit choisi parmi 10, 40, 100 et 400 Gbit/s.

Le résultat est écrit dans deux fichiers CSV (même format que le réseau réel).
"""

import csv
import random
import numpy as np

from graphe import distance_haversine

LAT_MIN, LAT_MAX = 33.0, 60.0
LON_MIN, LON_MAX = -10.0, 30.0
DEBITS_GBPS = [10, 40, 100, 400]


def distances_vers_tous(lats, lons, i):
    """Distances haversine (km) du routeur i vers tous les autres (vectorisé)."""
    phi1, phi2 = np.radians(lats[i]), np.radians(lats)
    dphi = phi2 - phi1
    dlambda = np.radians(lons - lons[i])
    a = np.sin(dphi / 2) ** 2 + np.cos(phi1) * np.cos(phi2) * np.sin(dlambda / 2) ** 2
    return 2 * 6371.0 * np.arcsin(np.sqrt(a))


def generer_reseau(n, k=3, graine=0):
    """Renvoie (noeuds, liens) sous forme de listes de dictionnaires."""
    rng = random.Random(graine)
    lats = np.array([rng.uniform(LAT_MIN, LAT_MAX) for _ in range(n)])
    lons = np.array([rng.uniform(LON_MIN, LON_MAX) for _ in range(n)])

    paires = set()
    for i in range(n):
        d = distances_vers_tous(lats, lons, i)
        d[i] = np.inf                                  # pas de boucle sur soi-même

        # Étape 2 : lien vers le plus proche des routeurs déjà placés
        if i > 0:
            j = int(np.argmin(d[:i]))
            paires.add((min(i, j), max(i, j)))

        # Étape 3 : liens vers les k plus proches voisins
        for j in np.argpartition(d, k)[:k]:
            j = int(j)
            paires.add((min(i, j), max(i, j)))

    noeuds = [{"id": i, "nom": "R" + str(i), "lat": round(lats[i], 4), "lon": round(lons[i], 4)}
              for i in range(n)]

    liens = []
    for u, v in sorted(paires):
        vol = distance_haversine(lats[u], lons[u], lats[v], lons[v])
        liens.append({"u": u, "v": v,
                      "longueur_fibre_km": round(vol * rng.uniform(1.1, 1.6), 2),
                      "debit_gbps": rng.choice(DEBITS_GBPS)})
    return noeuds, liens


def ecrire_csv(noeuds, liens, fichier_noeuds, fichier_liens):
    with open(fichier_noeuds, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["id", "nom", "lat", "lon"])
        w.writeheader()
        w.writerows(noeuds)
    with open(fichier_liens, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["u", "v", "longueur_fibre_km", "debit_gbps"])
        w.writeheader()
        w.writerows(liens)
