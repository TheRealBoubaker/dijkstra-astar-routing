"""
Tas binaire minimum (file de priorité), écrit à la main.

Le tas est stocké dans une liste. Pour un élément à l'indice i :
    - son parent est à l'indice (i - 1) // 2
    - ses enfants sont aux indices 2*i + 1 et 2*i + 2
La plus petite priorité est toujours à l'indice 0.

Complexités :
    inserer      -> O(log n)
    extraire_min -> O(log n)
"""


class TasBinaire:

    def __init__(self):
        self.donnees = []    # liste de triplets (priorite, compteur, element)
        self.compteur = 0    # sert à départager deux priorités égales

    def __len__(self):
        return len(self.donnees)

    def est_vide(self):
        return len(self.donnees) == 0

    def voir_min(self):
        """Renvoie la plus petite priorité sans la retirer."""
        return self.donnees[0][0]

    def inserer(self, priorite, element):
        # On ajoute à la fin, puis on fait "remonter" l'élément.
        self.donnees.append((priorite, self.compteur, element))
        self.compteur += 1
        self._remonter(len(self.donnees) - 1)

    def extraire_min(self):
        """Retire et renvoie (priorite, element) de plus petite priorité."""
        racine = self.donnees[0]
        dernier = self.donnees.pop()
        if self.donnees:
            # On met le dernier élément à la racine, puis on le fait "descendre".
            self.donnees[0] = dernier
            self._descendre(0)
        return racine[0], racine[2]

    def _remonter(self, i):
        while i > 0:
            parent = (i - 1) // 2
            if self.donnees[i] < self.donnees[parent]:
                self.donnees[i], self.donnees[parent] = self.donnees[parent], self.donnees[i]
                i = parent
            else:
                break

    def _descendre(self, i):
        n = len(self.donnees)
        while True:
            gauche = 2 * i + 1
            droite = 2 * i + 2
            plus_petit = i
            if gauche < n and self.donnees[gauche] < self.donnees[plus_petit]:
                plus_petit = gauche
            if droite < n and self.donnees[droite] < self.donnees[plus_petit]:
                plus_petit = droite
            if plus_petit == i:
                break
            self.donnees[i], self.donnees[plus_petit] = self.donnees[plus_petit], self.donnees[i]
            i = plus_petit
