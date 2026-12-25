"""
Tests automatiques.  Lancer :  python tests/test_algos.py

On vérifie que :
    1. Dijkstra, A* et le bidirectionnel trouvent la même distance que
       Bellman-Ford (méthode lente mais simple, utilisée comme référence).
    2. Le chemin renvoyé est valide et sa longueur égale la distance.
    3. L'heuristique de A* est admissible et cohérente sur tous les jeux de tests.
"""

import os
import random
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from graphe import charger_reseau, heuristique_latence, heuristique_nulle
from dijkstra import dijkstra
from astar import astar
from bidirectionnel import dijkstra_bidirectionnel

DONNEES = os.path.join(os.path.dirname(__file__), "..", "donnees")


def bellman_ford(graphe, source):
    """Référence : on relâche toutes les arêtes jusqu'à ce que plus rien ne change."""
    dist = {u: float("inf") for u in graphe.voisins}
    dist[source] = 0.0
    change = True
    while change:
        change = False
        for u in graphe.voisins:
            for v, poids in graphe.voisins[u]:
                if dist[u] + poids < dist[v] - 1e-12:
                    dist[v] = dist[u] + poids
                    change = True
    return dist


def longueur_chemin(graphe, chemin):
    total = 0.0
    for a, b in zip(chemin, chemin[1:]):
        total += min(p for v, p in graphe.voisins[a] if v == b)   # le lien doit exister
    return total


def charger(nom, metrique):
    return charger_reseau(os.path.join(DONNEES, nom + "_noeuds.csv"),
                          os.path.join(DONNEES, nom + "_liens.csv"), metrique)


class TestPlusCourtChemin(unittest.TestCase):

    def verifier_reseau(self, nom, metrique, nb_sources=5):
        g = charger(nom, metrique)
        rng = random.Random(1)
        sommets = list(g.voisins)
        for _ in range(nb_sources):
            s = rng.choice(sommets)
            reference = bellman_ford(g, s)
            for t in rng.sample(sommets, 10):
                h = heuristique_latence(g, t) if metrique == "latence" else heuristique_nulle(g, t)
                for d, chemin, _ in (dijkstra(g, s, t), astar(g, s, t, h),
                                     dijkstra_bidirectionnel(g, s, t)):
                    self.assertAlmostEqual(d, reference[t], places=6)
                    self.assertEqual(chemin[0], s)
                    self.assertEqual(chemin[-1], t)
                    self.assertAlmostEqual(longueur_chemin(g, chemin), d, places=6)

    def test_euromed_latence(self):
        self.verifier_reseau("euromed", "latence")

    def test_euromed_ospf(self):
        self.verifier_reseau("euromed", "ospf")

    def test_synthetique_latence(self):
        self.verifier_reseau("synth_250", "latence")

    def test_synthetique_ospf(self):
        self.verifier_reseau("synth_250", "ospf")

    def test_source_egale_cible(self):
        g = charger("euromed", "latence")
        self.assertEqual(dijkstra(g, 0, 0)[0], 0.0)
        self.assertEqual(astar(g, 0, 0, heuristique_latence(g, 0))[0], 0.0)
        self.assertEqual(dijkstra_bidirectionnel(g, 0, 0)[0], 0.0)

    def test_heuristique_admissible_et_coherente(self):
        for nom in ["euromed", "synth_250", "synth_1000"]:
            g = charger(nom, "latence")
            for t in random.Random(2).sample(list(g.voisins), 5):
                h = heuristique_latence(g, t)
                vraie = bellman_ford(g, t)
                for u in g.voisins:
                    self.assertLessEqual(h(u), vraie[u] + 1e-9)          # admissible
                    for v, poids in g.voisins[u]:
                        self.assertLessEqual(h(u), poids + h(v) + 1e-9)  # cohérente


if __name__ == "__main__":
    unittest.main(verbosity=2)
