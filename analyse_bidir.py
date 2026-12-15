# =============================================================================
# analyse_bidir.py : pourquoi le bidirectionnel visite-t-il ~65-70 % des sommets
# de Dijkstra, et non 50 % (argument des deux disques de rayon delta/2) ?
# On teste deux hypothèses sur des instances fixées (graines fixées) :
#   H-a : des sommets seraient visités par les DEUX recherches (donc comptés 2 fois) ;
#   H-b : le rapport dépend de la distance s-t (effet de bord du domaine).
# Lancer : python analyse_bidir.py      (écrit aussi results/analyse_bidir.txt)
# =============================================================================

import os
import random

from generate import grille, geometrique, plus_grande_composante
from dijkstra import dijkstra
from bidir import bidir

GRAINE = 2026
NB_REQUETES = 300


def mesurer(G, rng):
    """Pour NB_REQUETES couples (s, t) de la plus grande composante, renvoie une liste
    de (distance s-t, visites Dijkstra, visites bidir, nb de sommets visités par les
    deux recherches), triée par distance croissante."""
    comp = plus_grande_composante(G)
    lignes = []
    while len(lignes) < NB_REQUETES:
        s, t = rng.choice(comp), rng.choice(comp)
        if s == t:
            continue                              # requête triviale : pas d'ensembles visités
        dist, _chemin, vis_dij = dijkstra(G, s, t)
        details = {}
        _d, _c, vis_bid = bidir(G, s, t, details)
        avant, arriere = details["avant"], details["arriere"]
        lignes.append((dist, vis_dij, vis_bid, len(avant & arriere)))
    lignes.sort()                                 # tri par distance s-t croissante
    return lignes


def rapport(L):
    """Visites du bidirectionnel / visites de Dijkstra (rapport des sommes)."""
    return sum(x[2] for x in L) / sum(x[1] for x in L)


def decrire(nom, G, sortie):
    lignes = mesurer(G, random.Random(GRAINE))
    doubles = sum(x[3] for x in lignes)           # sommets visités par les deux recherches
    sortie.append(f"{nom} ({G.nb_sommets()} sommets, {len(lignes)} requêtes)")
    sortie.append(f"  bidir / Dijkstra (visites) : {rapport(lignes):.3f}")
    sortie.append(f"  sommets visités par les DEUX recherches : {doubles} "
                  f"(sur {sum(x[2] for x in lignes)} visites au total)")
    tiers = len(lignes) // 3
    for etiq, L in (("tiers proche", lignes[:tiers]),
                    ("tiers moyen", lignes[tiers:2 * tiers]),
                    ("tiers lointain", lignes[2 * tiers:])):
        d_moy = sum(x[0] for x in L) / len(L)
        sortie.append(f"  {etiq:<15} distance s-t moyenne {d_moy:8.1f} : bidir / Dijkstra = {rapport(L):.3f}")
    sortie.append("")


if __name__ == "__main__":
    sortie = []
    decrire("Grille 120, 20 % d'obstacles", grille(120, 0.2, graine=GRAINE + 120), sortie)
    decrire("Grille 120, sans obstacle", grille(120, 0.0, graine=GRAINE + 120), sortie)
    decrire("Graphe géométrique 5000", geometrique(5000, 8, graine=GRAINE + 5000), sortie)
    texte = "\n".join(sortie)
    print(texte)
    os.makedirs("results", exist_ok=True)
    with open(os.path.join("results", "analyse_bidir.txt"), "w", encoding="utf-8") as f:
        f.write(texte + "\n")                     # encodage UTF-8 explicite (évite l'UTF-16 de PowerShell)