from heap import TasMin

INF = float("inf")   # +infini : "distance pas encore connue"


def reconstruire_chemin(pred, s, t):
    """Remonte de t vers s en suivant pred, puis renvoie le chemin dans le bon sens.
    Précondition : t a été atteint (la chaîne pred mène à s)."""
    chemin = [t]                          # on part de la destination
    while chemin[-1] != s:                # tant qu'on n'est pas revenu à la source
        chemin.append(pred[chemin[-1]])   # on ajoute le prédécesseur du dernier sommet
    chemin.reverse()                      # on obtenait t -> s : on inverse
    return chemin


def dijkstra(G, s, t):
    """Plus court chemin de s à t dans G (poids >= 0)."""
    d = {s: 0}            # d[v] : meilleure distance connue ; absent = INF

                          
    pred = {}             # pred[v] : sommet précédent sur le meilleur chemin connu
    visites = set()       # sommets visités = distance définitive
    F = TasMin()          # file de priorité des couples (distance, sommet)
    F.inserer((0, s))     # on démarre depuis la source, à distance 0

    while not F.est_vide():                  # tant qu'il reste des candidats
        du, u = F.extraire_min()             # candidat de plus petite distance
        if u in visites:                     # entrée périmée (u déjà finalisé
            continue                         # avec une meilleure distance) : on l'ignore
        visites.add(u)                       # u est visité : du = distance définitive
        if u == t:                           # la destination est finalisée :
            break                            
        for v, w in G.voisins(u):            # relaxation des arcs sortant de u
            nd = du + w                      # distance de v en passant par u
            if nd < d.get(v, INF):           # amélioration ?
                d[v] = nd                    # nouvelle meilleure distance
                pred[v] = u                  # on retient d'où l'on vient
                F.inserer((nd, v))           # on (ré)insère v avec sa nouvelle priorité

    if t not in visites:                     # t jamais atteint : pas de chemin
        return INF, [], len(visites)
    return d[t], reconstruire_chemin(pred, s, t), len(visites)


# -----------------------------------------------------------------------------
# Démonstration : python dijkstra.py   
# -----------------------------------------------------------------------------
if __name__ == "__main__":
    from graph import Graphe

    G = Graphe()
    for nom in "ABCDE":
        G.ajouter_sommet(nom, 0, 0)          
    G.ajouter_arc("A", "B", 4)
    G.ajouter_arc("A", "C", 1)
    G.ajouter_arc("C", "B", 2)
    G.ajouter_arc("B", "D", 1)
    G.ajouter_arc("C", "D", 5)
    G.ajouter_arc("D", "E", 3)
    print(dijkstra(G, "A", "E"))  
    print(dijkstra(G, "E", "A"))   
    print(dijkstra(G, "A", "A"))   