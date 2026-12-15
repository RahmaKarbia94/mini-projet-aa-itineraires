# =============================================================================
# heap.py : tas binaire min (file de priorité)
# -----------------------------------------------------------------------------
# Un tas binaire min est un arbre binaire quasi complet stocké dans un tableau t
# (indices depuis 0). Pour le nœud d'indice i :
#   parent : (i - 1) // 2      enfant gauche : 2i + 1      enfant droit : 2i + 2
# Propriété du tas : chaque nœud <= ses deux enfants, donc le MINIMUM est t[0].
# Hauteur = floor(log2 n)  =>  inserer et extraire_min en O(log n).
# Les éléments sont des tuples (distance, sommet) : Python les compare
# dans l'ordre lexicographique (d'abord la distance, puis le sommet en cas d'égalité).
# =============================================================================


class TasMin:
    """Tas binaire min implémenté à la main (sans bibliothèque)."""

    def __init__(self):
        self.t = []                    # tableau du tas, initialement vide

    def est_vide(self):
        """Vrai si le tas ne contient aucun élément. O(1)."""
        return len(self.t) == 0

    def taille(self):
        """Nombre d'éléments du tas. O(1)."""
        return len(self.t)

    def minimum(self):
        """Renvoie le plus petit élément SANS le retirer. O(1)."""
        if self.est_vide():
            raise IndexError("tas vide")
        return self.t[0]               # le minimum est toujours à la racine

    def inserer(self, element):
        """Insère un élément. O(log n).
        Principe : on le pose à la fin (case libre la plus proche), puis on le
        fait MONTER tant qu'il est plus petit que son parent."""
        self.t.append(element)                 # ajout à la fin du tableau
        self._monter(len(self.t) - 1)          # remontée depuis cette dernière case

    def extraire_min(self):
        """Retire et renvoie le plus petit élément. O(log n).
        Principe : on prend la racine, on met le DERNIER élément à sa place
        (l'arbre reste complet), puis on le fait DESCENDRE à sa bonne place."""
        if self.est_vide():
            raise IndexError("tas vide")
        racine = self.t[0]                     # minimum à renvoyer
        dernier = self.t.pop()                 # retire le dernier élément (O(1))
        if self.t:                             # s'il reste au moins un élément
            self.t[0] = dernier                # le dernier prend la place de la racine
            self._descendre(0)                 # et descend jusqu'à sa bonne place
        return racine

    def _monter(self, i):
        """Remonte l'élément d'indice i tant qu'il est < à son parent."""
        while i > 0:                           # tant qu'on n'est pas à la racine
            p = (i - 1) // 2                   # indice du parent
            if self.t[i] < self.t[p]:          # plus petit que son parent ?
                self.t[i], self.t[p] = self.t[p], self.t[i]  # échange
                i = p                          # on continue depuis la place du parent
            else:
                break                          # parent <= enfant : propriété rétablie

    def _descendre(self, i):
        """Descend l'élément d'indice i vers son plus petit enfant tant qu'il
        est plus grand que lui."""
        n = len(self.t)
        while True:
            g = 2 * i + 1                      # indice de l'enfant gauche
            d = 2 * i + 2                      # indice de l'enfant droit
            m = i                              # m : indice du plus petit parmi i, g, d
            if g < n and self.t[g] < self.t[m]:
                m = g                          # l'enfant gauche existe et est plus petit
            if d < n and self.t[d] < self.t[m]:
                m = d                          # l'enfant droit existe et est plus petit
            if m == i:
                break                          # i <= ses enfants : à sa place
            self.t[i], self.t[m] = self.t[m], self.t[i]      # échange avec le plus petit enfant
            i = m                              # on continue depuis la nouvelle position


# -----------------------------------------------------------------------------
# Démonstration : python heap.py  (reproduit le tableau de déroulement du cours)
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    T = TasMin()
    for e in [1, 3, 2, 7, 4]:
        T.inserer(e)
    print(T.t)                  # [1, 3, 2, 7, 4]
    T.inserer(0)
    print(T.t)                  # [0, 3, 1, 7, 4, 2]
    print(T.extraire_min())     # 0
    print(T.t)                  # [1, 3, 2, 7, 4]