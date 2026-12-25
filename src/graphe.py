"""
Modélisation d'un réseau IP sous forme de graphe pondéré non orienté.

    - un sommet = un routeur (placé dans une ville, avec latitude/longitude)
    - une arête = un lien fibre entre deux routeurs

Chaque lien a deux poids possibles :
    - "latence" : temps de propagation en millisecondes
    - "ospf"    : coût OSPF = débit de référence / débit du lien
"""

import csv
import math

RAYON_TERRE_KM = 6371.0
VITESSE_FIBRE_KM_PAR_MS = 200.0     # lumière dans la fibre ~ 200 000 km/s
DEBIT_REFERENCE_GBPS = 400.0        # débit de référence pour le coût OSPF


def distance_haversine(lat1, lon1, lat2, lon2):
    """Distance à vol d'oiseau (en km) entre deux points GPS."""
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * RAYON_TERRE_KM * math.asin(math.sqrt(a))


def cout_ospf(debit_gbps):
    """Coût OSPF d'un lien : plus le lien est rapide, plus le coût est faible."""
    return max(1, round(DEBIT_REFERENCE_GBPS / debit_gbps))


class Graphe:

    def __init__(self):
        self.noms = {}         # id -> nom de la ville
        self.coords = {}       # id -> (latitude, longitude)
        self.voisins = {}      # id -> liste de (voisin, poids)
        self.nb_aretes = 0

    def ajouter_sommet(self, id_sommet, nom, lat, lon):
        self.noms[id_sommet] = nom
        self.coords[id_sommet] = (lat, lon)
        self.voisins[id_sommet] = []

    def ajouter_arete(self, u, v, poids):
        # Lien non orienté : on l'ajoute dans les deux sens.
        self.voisins[u].append((v, poids))
        self.voisins[v].append((u, poids))
        self.nb_aretes += 1

    def nb_sommets(self):
        return len(self.voisins)

    def vol_oiseau_km(self, u, v):
        lat1, lon1 = self.coords[u]
        lat2, lon2 = self.coords[v]
        return distance_haversine(lat1, lon1, lat2, lon2)


def charger_reseau(fichier_noeuds, fichier_liens, metrique="latence"):
    """
    Lit deux fichiers CSV et construit le graphe.
        noeuds.csv : id, nom, lat, lon
        liens.csv  : u, v, longueur_fibre_km, debit_gbps
    metrique = "latence" ou "ospf"
    """
    g = Graphe()

    with open(fichier_noeuds, encoding="utf-8") as f:
        for ligne in csv.DictReader(f):
            g.ajouter_sommet(int(ligne["id"]), ligne["nom"],
                             float(ligne["lat"]), float(ligne["lon"]))

    with open(fichier_liens, encoding="utf-8") as f:
        for ligne in csv.DictReader(f):
            u, v = int(ligne["u"]), int(ligne["v"])
            if metrique == "latence":
                poids = float(ligne["longueur_fibre_km"]) / VITESSE_FIBRE_KM_PAR_MS
            elif metrique == "ospf":
                poids = cout_ospf(float(ligne["debit_gbps"]))
            else:
                raise ValueError("metrique inconnue : " + metrique)
            g.ajouter_arete(u, v, poids)

    return g


def heuristique_latence(graphe, cible):
    """
    Heuristique de A* pour la métrique "latence" :
        h(u) = distance à vol d'oiseau(u, cible) / vitesse de la lumière dans la fibre
    C'est la latence minimale possible : aucun signal ne va plus vite
    que la lumière en ligne droite. Donc h ne surestime jamais (admissible).
    """
    lat_c, lon_c = graphe.coords[cible]

    def h(u):
        lat, lon = graphe.coords[u]
        return distance_haversine(lat, lon, lat_c, lon_c) / VITESSE_FIBRE_KM_PAR_MS

    return h


def heuristique_nulle(graphe, cible):
    """Pour la métrique OSPF on n'a pas de borne géographique : h = 0."""
    return lambda u: 0.0


def reconstruire_chemin(parent, source, cible):
    """Remonte les parents depuis la cible jusqu'à la source."""
    if cible not in parent and cible != source:
        return []
    chemin = [cible]
    while chemin[-1] != source:
        chemin.append(parent[chemin[-1]])
    chemin.reverse()
    return chemin
