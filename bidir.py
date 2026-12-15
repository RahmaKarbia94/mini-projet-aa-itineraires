# =============================================================================
# bidir.py : Dijkstra bidirectionnel (bonus)
# -----------------------------------------------------------------------------
# Même interface : bidir(G, s, t) -> (distance, chemin, nb_visites)
# Deux recherches de Dijkstra : "avant" depuis s, "arrière" depuis t. Elles
# s'étendent à tour de rôle (celle dont la plus petite clé est la plus petite).
# mu = longueur du meilleur chemin complet connu. Arrêt : h_avant + h_arriere >= mu.
# nb_visites = sommets visités par la recherche avant + par la recherche arrière
# (un sommet visité par les deux compte deux fois : c'est du travail fourni deux fois).
# HYPOTHÈSE : G symétrique (chaque arc u->v a son arc v->u de même poids), ce qui
# est le cas des graphes de generate.py. Alors le graphe inversé est G lui-même.
# Complexité : O((V + E) log V) au pire, comme Dijkstra ; en pratique ~2x moins de
# sommets visités.
# =============================================================================

from heap import TasMin
from dijkstra import INF, reconstruire_chemin


def est_symetrique(G):
    """Vrai si pour tout arc (u, v, w) l'arc (v, u, w) existe. O(E * degré)."""
    for u in G.adj:
        for v, w in G.voisins(u):
            if (u, w) not in G.voisins(v):   # cherche l'arc retour avec le même poids
                return False
    return True


def bidir(G, s, t, details=None):
    """Plus court chemin de s à t par Dijkstra bidirectionnel (G symétrique).
    details (facultatif) : dictionnaire rempli avec les ensembles de sommets visités
    par chaque recherche (clés "avant" et "arriere"), pour analyse_bidir.py."""
    if s == t:
        return 0, [s], 1                     # cas trivial, même convention que Dijkstra

    # Indice 0 = recherche AVANT (depuis s) ; indice 1 = recherche ARRIÈRE (depuis t)
    d = [{s: 0}, {t: 0}]                     # distances connues (absent = INF)
    pred = [{}, {}]                          # prédécesseurs dans chaque recherche
    vis = [set(), set()]                     # sommets visités (distance définitive)
    F = [TasMin(), TasMin()]                 # files de priorité (distance, sommet)
    F[0].inserer((0, s))
    F[1].inserer((0, t))
    mu = INF                                 # meilleur chemin complet trouvé
    arete = None                             # arc (a, b) de jonction : a côté avant, b côté arrière

    while True:
        # 1) nettoyer la tête de chaque file (entrées périmées) et lire les clés minimales
        cles = []
        for i in (0, 1):
            while not F[i].est_vide() and F[i].minimum()[1] in vis[i]:
                F[i].extraire_min()          # sommet déjà visité : entrée périmée
            cles.append(F[i].minimum()[0] if not F[i].est_vide() else INF)

        # 2) condition d'arrêt : aucun chemin plus court que mu ne peut encore apparaître
        if cles[0] + cles[1] >= mu:
            break

        # 3) on étend la recherche dont la clé minimale est la plus petite
        i = 0 if cles[0] <= cles[1] else 1
        j = 1 - i                            # l'autre recherche
        du, u = F[i].extraire_min()          # sommet non périmé, du = d[i][u] définitive
        vis[i].add(u)

        for v, w in G.voisins(u):
            # (a) chemin complet via l'arc (u, v) si v est étiqueté par l'autre recherche
            if v in d[j]:
                candidat = du + w + d[j][v]  # longueur d'un VRAI chemin s -> t
                if candidat < mu:
                    mu = candidat
                    arete = (u, v) if i == 0 else (v, u)   # toujours (côté avant, côté arrière)
            # (b) relaxation classique dans la recherche i
            nd = du + w
            if nd < d[i].get(v, INF):
                d[i][v] = nd
                pred[i][v] = u
                F[i].inserer((nd, v))

    nb = len(vis[0]) + len(vis[1])           # sommets visités, les deux recherches ensemble
    if details is not None:                  # sortie facultative, utilisée par analyse_bidir.py
        details["avant"], details["arriere"] = vis[0], vis[1]
    if mu == INF:
        return INF, [], nb                   # t inaccessible depuis s

    a, b = arete
    avant = reconstruire_chemin(pred[0], s, a)   # s ... a (suit pred de la recherche avant)
    arriere = [b]                                # b ... t : pred[1][x] = sommet suivant vers t
    while arriere[-1] != t:
        arriere.append(pred[1][arriere[-1]])
    return mu, avant + arriere, nb


# -----------------------------------------------------------------------------
# Démonstration : python bidir.py   (reproduit le tableau de déroulement)
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    from graph import Graphe
    from dijkstra import dijkstra

    G = Graphe()
    for nom in ["s", "m", "x", "y", "t"]:
        G.ajouter_sommet(nom, 0, 0)          # coordonnées sans importance pour Dijkstra
    for u, v, w in [("s", "m", 3), ("m", "t", 3), ("s", "x", 1), ("x", "y", 3), ("y", "t", 1)]:
        G.ajouter_arete(u, v, w)
    print("Bidirectionnel:", bidir(G, "s", "t"))     # (5, ['s', 'x', 'y', 't'], 4)
    print("Dijkstra      :", dijkstra(G, "s", "t"))  # (5, ['s', 'x', 'y', 't'], 5)