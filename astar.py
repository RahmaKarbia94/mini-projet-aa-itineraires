# =============================================================================
# astar.py : plus court chemin par A* (heuristique = distance à vol d'oiseau)
# -----------------------------------------------------------------------------
# Même interface que dijkstra : astar(G, s, t) -> (distance, chemin, nb_visites)
# Différence avec Dijkstra : la file est ordonnée par f(u) = d(u) + h(u), où
#   h(u) = distance euclidienne de u à t (estimation du reste du trajet).
# Hypothèse (garantie par generate.py) : poids de chaque arc >= distance à vol
# d'oiseau. Alors h est ADMISSIBLE et COHÉRENTE : un sommet visité a déjà sa
# distance définitive, on ne le rouvre jamais.
# Complexité au pire : O((V + E) log V), comme Dijkstra (h coûte O(1)).
# =============================================================================

from heap import TasMin
from dijkstra import INF, reconstruire_chemin


def astar(G, s, t):
    """Plus court chemin de s à t dans G (poids >= distance à vol d'oiseau)."""
    d = {s: 0}            # d[v] : meilleure distance connue de s à v (g dans la littérature)
    pred = {}             # pred[v] : sommet précédent sur le meilleur chemin connu
    visites = set()       # sommets visités = distance définitive
    F = TasMin()          # file de priorité des couples (f, sommet)
    F.inserer((G.distance_vol_oiseau(s, t), s))   # f(s) = d(s) + h(s) = 0 + h(s)

    while not F.est_vide():                  # tant qu'il reste des candidats
        f, u = F.extraire_min()              # candidat de plus petit f = d + h
        if u in visites:                     # entrée périmée : u déjà finalisé
            continue
        visites.add(u)                       # u visité : d[u] est définitive
        if u == t:                           # destination finalisée : on s'arrête
            break
        du = d[u]                            # distance définitive de s à u
        for v, w in G.voisins(u):            # relaxation des arcs sortant de u
            if v in visites:                 # v déjà finalisé : rien à améliorer
                continue                     # (théoriquement jamais d'amélioration ;
                                             #  protège aussi des erreurs d'arrondi)
            nd = du + w                      # distance de v en passant par u
            if nd < d.get(v, INF):           # amélioration ?
                d[v] = nd
                pred[v] = u
                # priorité = déjà parcouru + estimation du reste (vol d'oiseau v -> t)
                F.inserer((nd + G.distance_vol_oiseau(v, t), v))

    if t not in visites:                     # t inaccessible
        return INF, [], len(visites)
    return d[t], reconstruire_chemin(pred, s, t), len(visites)


# -----------------------------------------------------------------------------
# Démonstration : python astar.py   (reproduit le tableau de déroulement)
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    from graph import Graphe
    from dijkstra import dijkstra

    G = Graphe()
    for nom, x, y in [("S", 0, 0), ("P", 2, 0), ("T", 4, 0), ("U", 0, 2), ("V", 0, -2)]:
        G.ajouter_sommet(nom, x, y)
    for u, v in [("S", "P"), ("P", "T"), ("S", "U"), ("S", "V")]:
        G.ajouter_arete(u, v, 2)             # poids 2 = distance euclidienne exacte
    print("A*      :", astar(G, "S", "T"))     # (4, ['S', 'P', 'T'], 3)
    print("Dijkstra:", dijkstra(G, "S", "T"))  # (4, ['S', 'P', 'T'], 5)