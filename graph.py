# =============================================================================
# graph.py : modélisation du réseau routier
# -----------------------------------------------------------------------------
# Un réseau routier est un graphe orienté pondéré G = (X, U) :
#   - X : sommets = intersections, chacune avec une position (x, y) ;
#   - U : arcs = tronçons de route, chacun avec un poids = sa longueur.
# Représentation : LISTE D'ADJACENCE
#   adj[u] = [(v1, w1), (v2, w2), ...] signifie : arcs u->v1 (poids w1), u->v2 (poids w2)...
# Mémoire : O(V + E).  Parcours des voisins de u : O(deg(u)).
# =============================================================================

import math  # bibliothèque standard : uniquement pour la racine carrée


class Graphe:
    """Graphe orienté pondéré avec coordonnées planes."""

    def __init__(self):
        # sommet -> liste de (voisin, poids) pour les arcs SORTANT du sommet
        self.adj = {}
        # sommet -> (x, y) : position du sommet (utilisée par A*)
        self.coords = {}

    def ajouter_sommet(self, u, x, y):
        """Ajoute le sommet u situé en (x, y).
        Complexité : O(1)."""
        self.coords[u] = (x, y)        # enregistre la position de u
        self.adj.setdefault(u, [])     # crée la liste de voisins si u est nouveau
                                       # (sans écraser une liste déjà existante)

    def ajouter_arc(self, u, v, poids):
        """Ajoute l'arc u -> v de poids donné.
        Précondition : u et v existent ; poids >= 0.
        Complexité : O(1)."""
        if poids < 0:                  # Dijkstra/A* sont faux avec un poids négatif
            raise ValueError("poids négatif interdit")
        self.adj[u].append((v, poids)) # u a désormais un voisin de plus : v

    def ajouter_arete(self, u, v, poids):
        """Route à double sens = deux arcs opposés de même poids."""
        self.ajouter_arc(u, v, poids)  # sens u -> v
        self.ajouter_arc(v, u, poids)  # sens v -> u

    def voisins(self, u):
        """Renvoie la liste des (v, poids) des arcs sortant de u. O(1)."""
        return self.adj[u]

    def sommets(self):
        """Renvoie la liste des sommets de X."""
        return list(self.adj.keys())

    def nb_sommets(self):
        """V = |X|."""
        return len(self.adj)

    def nb_arcs(self):
        """E = |U| = somme des degrés sortants. O(V)."""
        total = 0
        for u in self.adj:             # pour chaque sommet u
            total += len(self.adj[u])  # on ajoute son nombre d'arcs sortants
        return total

    def distance_vol_oiseau(self, u, v):
        """Distance euclidienne entre u et v (heuristique de A*). O(1)."""
        xu, yu = self.coords[u]        # position de u
        xv, yv = self.coords[v]        # position de v
        return math.sqrt((xu - xv) ** 2 + (yu - yv) ** 2)


# -----------------------------------------------------------------------------
# Démonstration : python graph.py
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    G = Graphe()
    G.ajouter_sommet("A", 0, 0)
    G.ajouter_sommet("B", 3, 4)
    G.ajouter_sommet("C", 3, 6)
    G.ajouter_arete("A", "B", 5)       # A <-> B, longueur 5
    G.ajouter_arc("B", "C", 2)         # B -> C seulement
    print(G.adj)                       # {'A': [('B', 5)], 'B': [('A', 5), ('C', 2)], 'C': []}
    print(G.nb_sommets(), G.nb_arcs()) # 3 3
    print(G.distance_vol_oiseau("A", "B"))  # 5.0  (triangle 3-4-5)