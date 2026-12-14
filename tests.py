# =============================================================================
# tests.py : tests automatiques du projet. Lancer : python tests.py
# -----------------------------------------------------------------------------
# - tas binaire contre sorted() ;
# - Dijkstra sur les cas à la main (tableau de déroulement du cours) ;
# - chaque algorithme (dictionnaire ALGOS) contre l'oracle Bellman-Ford sur
#   TOUTES les paires (s, t) de petits graphes (grilles et graphes géométriques).
# Chaque test lève AssertionError s'il échoue. Code de sortie 0 = tout est correct.
# =============================================================================

import random

from graph import Graphe
from heap import TasMin
from dijkstra import dijkstra, INF
from generate import grille, geometrique, plus_grande_composante, poids_admissibles

EPS = 1e-9   # tolérance : les sommes de flottants dépendent de l'ordre des additions

# Algorithmes testés : nom -> fonction algo(G, s, t) -> (distance, chemin, nb_visites)
# (on ajoutera "A*" et "Bidirectionnel" quand ils seront écrits)
ALGOS = {"Dijkstra": dijkstra}


# ------------------------------- outils --------------------------------------
def proches(a, b):
    """Égalité de deux distances à EPS près ; INF n'est égal qu'à INF."""
    if a == INF or b == INF:
        return a == b
    return abs(a - b) <= EPS


def bellman_ford(G, s):
    """ORACLE : distances de s vers tous les sommets, sans tas ni choix glouton.
    Relaxe tous les arcs, passe après passe. Complexité : O(V * E)."""
    d = {u: INF for u in G.sommets()}           # d[u] = +infini partout...
    d[s] = 0                                    # ...sauf la source
    for _ in range(G.nb_sommets() - 1):         # V - 1 passes suffisent
        modifie = False
        for u in G.sommets():
            if d[u] == INF:
                continue                        # u pas encore atteint : rien à relaxer
            for v, w in G.voisins(u):
                if d[u] + w < d[v]:             # relaxation de l'arc (u, v)
                    d[v] = d[u] + w
                    modifie = True
        if not modifie:
            break                               # stabilisé : passes suivantes inutiles
    return d


def longueur_chemin(G, chemin):
    """Somme des poids le long du chemin ; vérifie que chaque arc existe.
    S'il y a des arcs parallèles, on prend le plus léger (le plus court chemin le ferait)."""
    total = 0
    for a, b in zip(chemin, chemin[1:]):        # couples de sommets consécutifs
        poids = [w for v, w in G.voisins(a) if v == b]
        assert poids, f"arc {a}->{b} inexistant dans le chemin"
        total += min(poids)
    return total


def est_un_tas(T):
    """Propriété du tas : chaque parent <= son enfant."""
    for i in range(1, T.taille()):
        if T.t[(i - 1) // 2] > T.t[i]:
            return False
    return True


def instances_de_test():
    """Petits graphes variés : grilles (obstacles 20 % et 35 %) et graphes
    géométriques peu denses (donc parfois non connexes : cas « inaccessible »)."""
    gs = []
    for g in range(4):
        gs.append(grille(8, 0.2, graine=g))
        gs.append(grille(8, 0.35, graine=g))
        gs.append(geometrique(40, 5, graine=g))
    return gs


# -------------------------------- tests --------------------------------------
def test_tas_vs_sorted():
    rng = random.Random(0)
    for _ in range(200):
        n = rng.randint(0, 60)
        # doublons volontaires (valeurs dans de petits intervalles) : teste l'égalité
        elements = [(rng.randint(0, 20), rng.randint(0, 5)) for _ in range(n)]
        T = TasMin()
        for e in elements:
            T.inserer(e)
            assert est_un_tas(T), "propriété du tas violée après inserer"
        sortie = []
        while not T.est_vide():
            sortie.append(T.extraire_min())
            assert est_un_tas(T), "propriété du tas violée après extraire_min"
        assert sortie == sorted(elements), "ordre d'extraction différent de sorted()"


def test_tas_entrelace():
    rng = random.Random(1)
    T, ref = TasMin(), []                       # ref : liste de référence
    for _ in range(2000):
        if ref and rng.random() < 0.4:          # 40 % d'extractions
            attendu = min(ref)
            ref.remove(attendu)
            assert T.extraire_min() == attendu
        else:                                   # 60 % d'insertions
            e = (rng.randint(0, 50), rng.randint(0, 9))
            ref.append(e)
            T.inserer(e)
        assert T.taille() == len(ref)
        if ref:
            assert T.minimum() == min(ref)      # minimum() ne retire rien


def test_tas_vide():
    T = TasMin()
    for operation in (T.extraire_min, T.minimum):
        try:
            operation()
            assert False, "IndexError attendue sur un tas vide"
        except IndexError:
            pass                                # comportement attendu


def test_poids_negatif():
    G = Graphe()
    G.ajouter_sommet("A", 0, 0)
    G.ajouter_sommet("B", 1, 0)
    try:
        G.ajouter_arc("A", "B", -1)
        assert False, "ValueError attendue pour un poids négatif"
    except ValueError:
        pass


def test_dijkstra_cas_main():
    # graphe du tableau de déroulement : A->B 4, A->C 1, C->B 2, B->D 1, C->D 5, D->E 3
    G = Graphe()
    for nom in "ABCDE":
        G.ajouter_sommet(nom, 0, 0)
    for u, v, w in [("A", "B", 4), ("A", "C", 1), ("C", "B", 2),
                    ("B", "D", 1), ("C", "D", 5), ("D", "E", 3)]:
        G.ajouter_arc(u, v, w)
    assert dijkstra(G, "A", "E") == (7, ["A", "C", "B", "D", "E"], 5)
    assert dijkstra(G, "E", "A") == (INF, [], 1)     # E n'a aucun arc sortant
    assert dijkstra(G, "A", "A") == (0, ["A"], 1)    # s = t


def test_generation():
    # reproductibilité : même graine => même graphe
    a, b = grille(10, 0.2, graine=3), grille(10, 0.2, graine=3)
    assert a.adj == b.adj and a.coords == b.coords
    a, b = geometrique(100, 6, graine=3), geometrique(100, 6, graine=3)
    assert a.adj == b.adj and a.coords == b.coords
    for G in instances_de_test():
        assert poids_admissibles(G), "poids < distance à vol d'oiseau"
        comp = plus_grande_composante(G)
        ref = bellman_ford(G, comp[0])
        accessibles = sum(1 for u in ref if ref[u] < INF)
        # graphe non orienté : la composante de comp[0] = ensemble des sommets accessibles
        assert len(comp) == accessibles, "composante incohérente avec l'oracle"


def test_algos_vs_oracle():
    for G in instances_de_test():
        sommets = G.sommets()
        for s in sommets:
            ref = bellman_ford(G, s)            # un seul oracle par source
            for t in sommets:
                for nom, algo in ALGOS.items():
                    dist, chemin, nb = algo(G, s, t)
                    msg = f"{nom} (s={s}, t={t})"
                    assert proches(dist, ref[t]), f"{msg} : distance {dist} != oracle {ref[t]}"
                    if dist == INF:
                        assert chemin == [], f"{msg} : chemin non vide alors qu'inaccessible"
                    else:
                        assert chemin[0] == s and chemin[-1] == t, f"{msg} : extrémités fausses"
                        assert proches(longueur_chemin(G, chemin), dist), \
                            f"{msg} : longueur du chemin != distance"
                    assert 1 <= nb <= G.nb_sommets(), f"{msg} : nb_visites aberrant ({nb})"


# ------------------------------- lancement -----------------------------------
TESTS = [test_tas_vs_sorted, test_tas_entrelace, test_tas_vide, test_poids_negatif,
         test_dijkstra_cas_main, test_generation, test_algos_vs_oracle]

if __name__ == "__main__":
    echecs = 0
    for test in TESTS:
        try:
            test()
            print("OK    ", test.__name__)
        except AssertionError as erreur:
            echecs += 1
            print("ÉCHEC ", test.__name__, "->", erreur)
    print(f"\n{len(TESTS) - echecs}/{len(TESTS)} tests réussis")
    raise SystemExit(1 if echecs else 0)       # code 1 si au moins un échec