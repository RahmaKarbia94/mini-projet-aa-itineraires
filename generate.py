# =============================================================================
# generate.py : génération d'instances reproductibles de réseaux routiers
# -----------------------------------------------------------------------------
# Deux familles :
#   - grille(n, p_obstacle, graine)         : damier n x n avec obstacles
#   - geometrique(n, degre_moyen, graine)   : points aléatoires reliés s'ils sont proches
# Règle fondamentale : poids de l'arc (u, v) = distance_vol_oiseau(u, v) * facteur,
# avec facteur >= 1. Donc poids >= distance euclidienne, ce qui rend l'heuristique
# de A* admissible ET cohérente.
# Reproductibilité : même graine => même graphe (générateur local random.Random).
# =============================================================================

import math
import random

from graph import Graphe

FACTEUR_MAX = 1.3   # surcoût maximal d'un tronçon (trafic, feux, virages)


def _poids(G, u, v, rng):
    """Poids du tronçon u-v : distance à vol d'oiseau multipliée par un facteur
    tiré dans [1, FACTEUR_MAX[. Le facteur est >= 1 : poids >= distance."""
    facteur = 1.0 + (FACTEUR_MAX - 1.0) * rng.random()
    return G.distance_vol_oiseau(u, v) * facteur


def grille(n, p_obstacle=0.2, graine=0):
    """Grille n x n. Chaque case est bloquée avec la probabilité p_obstacle.
    Les cases libres sont des sommets (id = i*n + j, position (j, i)) reliés à
    leurs voisins libres de droite et du bas. Complexité : O(n^2)."""
    rng = random.Random(graine)          # générateur propre à cette instance
    G = Graphe()
    libres = set()                       # ensemble des identifiants des cases libres

    # 1) sommets : une case est libre si le tirage dépasse p_obstacle
    for i in range(n):
        for j in range(n):
            if rng.random() >= p_obstacle:
                u = i * n + j            # identifiant unique de la case (i, j)
                G.ajouter_sommet(u, j, i)    # x = colonne, y = ligne
                libres.add(u)

    # 2) arêtes : chaque case libre est reliée à droite et en bas si libres
    #    (ajouter_arete crée les deux sens, donc pas besoin de regarder gauche/haut)
    for i in range(n):
        for j in range(n):
            u = i * n + j
            if u not in libres:
                continue                 # case bloquée : aucun arc
            if j + 1 < n and (u + 1) in libres:      # voisin de droite
                G.ajouter_arete(u, u + 1, _poids(G, u, u + 1, rng))
            if i + 1 < n and (u + n) in libres:      # voisin du bas
                G.ajouter_arete(u, u + n, _poids(G, u, u + n, rng))
    return G


def geometrique(n, degre_moyen=8, graine=0, cote=1000.0):
    """Graphe géométrique aléatoire : n points dans [0, cote]^2, deux points sont
    reliés si leur distance est <= rayon. Le rayon est choisi pour obtenir
    environ degre_moyen voisins par sommet. Complexité attendue : O(n)
    grâce au découpage en cases (seaux)."""
    rng = random.Random(graine)
    G = Graphe()

    # 1) n points tirés uniformément dans le carré
    for u in range(n):
        G.ajouter_sommet(u, rng.random() * cote, rng.random() * cote)

    # 2) rayon tel que : nb attendu de voisins = n * pi * rayon^2 / cote^2 = degre_moyen
    rayon = cote * math.sqrt(degre_moyen / (math.pi * n))

    # 3) seaux : chaque sommet est rangé dans la case (cx, cy) de côté "rayon"
    seaux = {}
    for u in range(n):
        x, y = G.coords[u]
        case = (int(x // rayon), int(y // rayon))
        seaux.setdefault(case, []).append(u)

    # 4) arêtes : on ne cherche les voisins de u que dans les 9 cases autour de la sienne
    for u in range(n):
        x, y = G.coords[u]
        cx, cy = int(x // rayon), int(y // rayon)
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for v in seaux.get((cx + dx, cy + dy), []):
                    # v > u : chaque paire est traitée une seule fois
                    if v > u and G.distance_vol_oiseau(u, v) <= rayon:
                        G.ajouter_arete(u, v, _poids(G, u, v, rng))
    return G


def plus_grande_composante(G):
    """Liste des sommets de la plus grande composante connexe (graphe non orienté
    car construit avec ajouter_arete). Parcours en profondeur avec une pile.
    Complexité : O(V + E). Sert à tirer des couples (s, t) qui ont un chemin."""
    vus = set()
    meilleure = []
    for u in G.sommets():
        if u in vus:
            continue                     # u appartient à une composante déjà explorée
        comp = []                        # composante de u
        pile = [u]
        vus.add(u)                       # on marque à l'empilement : jamais empilé 2 fois
        while pile:
            x = pile.pop()               # on dépile un sommet
            comp.append(x)
            for y, _ in G.voisins(x):    # le poids ne sert pas ici
                if y not in vus:
                    vus.add(y)
                    pile.append(y)
        if len(comp) > len(meilleure):   # on garde la plus grande
            meilleure = comp
    return meilleure


def poids_admissibles(G):
    """Vrai si TOUS les arcs vérifient poids >= distance à vol d'oiseau
    (condition d'admissibilité de l'heuristique de A*). Utilisé par tests.py."""
    for u in G.adj:
        for v, w in G.voisins(u):
            if w < G.distance_vol_oiseau(u, v):
                return False
    return True


# -----------------------------------------------------------------------------
# Démonstration : python generate.py
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    G1 = grille(50, 0.2, graine=1)
    print("grille    :", G1.nb_sommets(), "sommets,", G1.nb_arcs(), "arcs,",
          len(plus_grande_composante(G1)), "dans la plus grande composante,",
          poids_admissibles(G1))                                  # ... True
    G2 = geometrique(2000, 8, graine=1)
    print("géométr.  :", G2.nb_sommets(), "sommets,", G2.nb_arcs(), "arcs,",
          len(plus_grande_composante(G2)), "dans la plus grande composante,",
          poids_admissibles(G2))                                  # ... True