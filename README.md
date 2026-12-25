# Mini-projet Algorithmique avancée – Sujet 1

**Calcul d'itinéraires dans un réseau : application au routage IP (OSPF)**
Anis Boubaker – Mastère GT M1 – 2026-2027

Le réseau routier du sujet est transposé à un réseau d'opérateur télécom :
les routeurs sont les sommets, les liens fibre sont les arêtes. Le problème
reste le même : trouver le plus court chemin dans un graphe pondéré.

Algorithmes implémentés (sans bibliothèque de graphes) :

| Fichier | Algorithme |
|---|---|
| `src/tas.py` | Tas binaire minimum (écrit à la main) |
| `src/dijkstra.py` | Méthode de base : Dijkstra avec tas binaire |
| `src/astar.py` | Méthode avancée : A* avec heuristique admissible |
| `src/bidirectionnel.py` | Bonus : Dijkstra bidirectionnel |

## Installation

Python 3.10 ou plus.

```
pip install -r requirements.txt
```

`numpy` sert seulement à générer les réseaux synthétiques, `matplotlib` à tracer les courbes.

## Utilisation

Toutes les commandes se lancent depuis le dossier du projet.

```
python src/preparer_donnees.py          # (re)crée les jeux de tests dans donnees/
python tests/test_algos.py              # tests automatiques
python src/demo.py                      # démo : Tunis -> Stockholm, latence
python src/demo.py Tunis Helsinki ospf  # autre requête, métrique OSPF
python src/experiences.py               # mesures + courbes (environ 1 minute)
```

## Organisation

```
src/
  tas.py               tas binaire
  graphe.py            graphe, lecture des CSV, heuristiques
  dijkstra.py          Dijkstra
  astar.py             A*
  bidirectionnel.py    Dijkstra bidirectionnel
  generateur.py        génération de réseaux synthétiques
  preparer_donnees.py  création des jeux de tests
  demo.py              démonstration sur le réseau Euro-Med
  experiences.py       mesures et courbes
tests/
  test_algos.py        comparaison avec Bellman-Ford + test de l'heuristique
donnees/
  euromed_*.csv        réseau réel : 34 villes, 54 liens (inspiré de GÉANT)
  synth_<n>_*.csv      réseaux synthétiques, n = 250 à 16 000 routeurs
resultats/
  mesures.csv          toutes les mesures
  fig*.png, demo*.png  courbes et cartes
rapport/
  rapport.pdf          rapport final
  rapport.tex          source LaTeX (xelatex rapport.tex)
```

## Format des données

- `*_noeuds.csv` : `id, nom, lat, lon`
- `*_liens.csv` : `u, v, longueur_fibre_km, debit_gbps`

Deux métriques sont calculées à partir des liens :

- **latence** (ms) = longueur de fibre / 200 km par ms (vitesse de la lumière dans la fibre)
- **coût OSPF** = 400 Gbit/s / débit du lien

## Heuristique de A*

h(u) = distance à vol d'oiseau(u, cible) / 200 km par ms.
C'est la latence minimale possible : elle ne surestime jamais la vraie latence (admissible).
Pour le coût OSPF il n'existe pas de borne géographique, donc h = 0 (A* devient Dijkstra).
