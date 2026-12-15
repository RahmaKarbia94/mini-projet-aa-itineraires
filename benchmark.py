# =============================================================================
# benchmark.py : mesures et courbes (sommets visités, temps par requête)
# -----------------------------------------------------------------------------
# Lancer :  python benchmark.py            (mesures complètes, quelques minutes)
#           python benchmark.py --rapide   (petites instances : vérification rapide)
# Sorties : results/resultats.csv et courbes PNG (results_rapide/ en mode rapide).
# Protocole : mêmes couples (s, t) pour tous les algorithmes ; graines fixées ;
# couples tirés dans la plus grande composante connexe ; temps = meilleur de
# REPETITIONS essais par requête, puis médiane sur les requêtes ; les distances
# des trois algorithmes sont comparées à chaque requête.
# =============================================================================

import csv
import os
import random
import sys
import time

from generate import grille, geometrique, plus_grande_composante
from dijkstra import dijkstra
from astar import astar
from bidir import bidir

# Algorithmes comparés (l'ordre fixe l'ordre des lignes et des courbes)
ALGOS = {"Dijkstra": dijkstra, "A*": astar, "Bidirectionnel": bidir}

GRAINE = 2026          # graine de base : même résultat à chaque exécution
P_OBSTACLES = 0.2      # taux d'obstacles des grilles des expériences 1
DEGRE_MOYEN = 8        # degré moyen des graphes géométriques

CONFIG_COMPLETE = {
    "grille": [20, 40, 80, 120, 160],                 # côté n : V ~ 0,8 n^2
    "geometrique": [500, 1000, 2000, 5000, 10000, 20000],
    "obstacles_n": 100,                               # côté de la grille de l'expérience 3
    "obstacles_p": [0.0, 0.1, 0.2, 0.3, 0.35],
    "requetes": 100,                                  # couples (s, t) par instance
    "repetitions": 3,                                 # essais par requête (on garde le meilleur)
}
CONFIG_RAPIDE = {
    "grille": [10, 20, 40],
    "geometrique": [200, 500, 1000],
    "obstacles_n": 40,
    "obstacles_p": [0.0, 0.2, 0.35],
    "requetes": 20,
    "repetitions": 1,
}


# ------------------------------- statistiques --------------------------------
def moyenne(valeurs):
    """Moyenne arithmétique d'une liste non vide."""
    return sum(valeurs) / len(valeurs)


def mediane(valeurs):
    """Valeur du milieu de la liste triée (moyenne des deux du milieu si taille paire)."""
    v = sorted(valeurs)
    m = len(v) // 2
    if len(v) % 2 == 1:
        return v[m]
    return (v[m - 1] + v[m]) / 2


# -------------------------------- mesures ------------------------------------
def tirer_couples(comp, k, rng):
    """k couples (s, t) distincts tirés dans la liste comp de sommets."""
    if len(comp) < 2:
        raise ValueError("composante trop petite pour tirer des couples")
    couples = []
    while len(couples) < k:
        s, t = rng.choice(comp), rng.choice(comp)
        if s != t:                                   # s = t donnerait une requête triviale
            couples.append((s, t))
    return couples


def mesurer(G, couples, repetitions):
    """Exécute chaque algorithme sur chaque couple. Renvoie, pour chaque algorithme,
    la liste des nombres de sommets visités et la liste des temps (en ms)."""
    res = {nom: {"visites": [], "temps": []} for nom in ALGOS}
    for s, t in couples:
        distances = {}
        for nom, algo in ALGOS.items():
            meilleur = float("inf")
            for _ in range(repetitions):             # on garde le meilleur temps :
                debut = time.perf_counter()          # le minimum est le moins perturbé
                dist, _chemin, nb = algo(G, s, t)    # par le système d'exploitation
                duree = time.perf_counter() - debut
                if duree < meilleur:
                    meilleur = duree
            res[nom]["visites"].append(nb)           # nb ne dépend pas de la répétition
            res[nom]["temps"].append(meilleur * 1000)  # secondes -> millisecondes
            distances[nom] = dist
        # garde-fou : un benchmark ne doit jamais mesurer un algorithme faux
        ref = distances["Dijkstra"]
        for nom, dist in distances.items():
            assert abs(dist - ref) <= 1e-9 * max(1.0, ref), \
                f"{nom} donne {dist} au lieu de {ref} pour (s={s}, t={t})"
    return res


def lignes_resultat(famille, parametre, G, res, nb_requetes):
    """Transforme les mesures d'une instance en lignes (une par algorithme)."""
    ref_vis = moyenne(res["Dijkstra"]["visites"])
    ref_tps = mediane(res["Dijkstra"]["temps"])
    lignes = []
    for nom in ALGOS:
        vis, tps = res[nom]["visites"], res[nom]["temps"]
        lignes.append({
            "famille": famille, "parametre": parametre,
            "V": G.nb_sommets(), "E": G.nb_arcs(), "algo": nom,
            "nb_requetes": nb_requetes,
            "visites_moyenne": round(moyenne(vis), 1),
            "visites_mediane": mediane(vis),
            "temps_median_ms": round(mediane(tps), 4),
            "temps_moyen_ms": round(moyenne(tps), 4),
            "ratio_visites": round(moyenne(vis) / ref_vis, 3),   # relatif à Dijkstra
            "ratio_temps": round(mediane(tps) / ref_tps, 3),     # relatif à Dijkstra
        })
    return lignes


def experience(famille, parametres, fabrique, cfg, rng):
    """Pour chaque paramètre : génère le graphe, tire les couples, mesure, affiche."""
    print(f"\n=== {famille} ===")
    print(f"{'param':>7} {'V':>7} {'algo':<15} {'visites':>9} {'temps ms':>10} "
          f"{'ratio vis.':>10} {'ratio tps':>10}")
    lignes = []
    for p in parametres:
        G = fabrique(p)                                      # instance reproductible
        couples = tirer_couples(plus_grande_composante(G), cfg["requetes"], rng)
        print(f"  ... mesure {famille}, paramètre {p} (V = {G.nb_sommets()})", flush=True)
        res = mesurer(G, couples, cfg["repetitions"])
        for l in lignes_resultat(famille, p, G, res, cfg["requetes"]):
            print(f"{l['parametre']:>7} {l['V']:>7} {l['algo']:<15} "
                  f"{l['visites_moyenne']:>9} {l['temps_median_ms']:>10} "
                  f"{l['ratio_visites']:>10} {l['ratio_temps']:>10}")
            lignes.append(l)
    return lignes


# ------------------------------ sorties --------------------------------------
def ecrire_csv(lignes, dossier):
    """Écrit toutes les lignes de résultats dans dossier/resultats.csv (UTF-8)."""
    os.makedirs(dossier, exist_ok=True)                      # crée le dossier au besoin
    chemin = os.path.join(dossier, "resultats.csv")
    with open(chemin, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(lignes[0].keys()))
        w.writeheader()
        w.writerows(lignes)
    print("\nÉcrit :", chemin)


def tracer(lignes, dossier):
    """Courbes en échelle log-log (V en abscisse), plus la courbe des obstacles."""
    try:
        import matplotlib
        matplotlib.use("Agg")                                # pas de fenêtre : on écrit des PNG
        import matplotlib.pyplot as plt
    except ImportError:
        print("matplotlib absent : courbes non tracées (pip install matplotlib)")
        return
    marques = {"Dijkstra": "o", "A*": "s", "Bidirectionnel": "^"}

    # --- courbes 1 et 2 : visites et temps en fonction de V ---
    for famille, titre in (("grille", "Grille (20 % d'obstacles)"),
                           ("geometrique", "Graphe géométrique (degré moyen ≈ 8)")):
        sel = [l for l in lignes if l["famille"] == famille]
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4))
        for nom in ALGOS:
            pts = sorted((l["V"], l["visites_moyenne"], l["temps_median_ms"])
                         for l in sel if l["algo"] == nom)
            xs = [p[0] for p in pts]
            ax1.plot(xs, [p[1] for p in pts], marker=marques[nom], label=nom)
            ax2.plot(xs, [p[2] for p in pts], marker=marques[nom], label=nom)
        for ax, etiquette in ((ax1, "Sommets visités (moyenne)"),
                              (ax2, "Temps par requête (ms, médiane)")):
            ax.set_xscale("log")
            ax.set_yscale("log")
            ax.set_xlabel("Nombre de sommets V")
            ax.set_ylabel(etiquette)
            ax.grid(True, which="both", alpha=0.3)
            ax.legend()
        fig.suptitle(titre)
        fig.tight_layout()
        fig.savefig(os.path.join(dossier, f"courbes_{famille}.png"), dpi=150)
        plt.close(fig)

    # --- courbe 3 : rapport à Dijkstra en fonction du taux d'obstacles ---
    sel = [l for l in lignes if l["famille"] == "obstacles"]
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4))
    for nom in ALGOS:
        pts = sorted((l["parametre"], l["ratio_visites"], l["ratio_temps"])
                     for l in sel if l["algo"] == nom)
        xs = [100 * p[0] for p in pts]                       # taux en %
        ax1.plot(xs, [p[1] for p in pts], marker=marques[nom], label=nom)
        ax2.plot(xs, [p[2] for p in pts], marker=marques[nom], label=nom)
    for ax, etiquette in ((ax1, "Visites / visites de Dijkstra"),
                          (ax2, "Temps / temps de Dijkstra")):
        ax.set_xlabel("Taux d'obstacles (%)")
        ax.set_ylabel(etiquette)
        ax.grid(True, alpha=0.3)
        ax.legend()
    fig.suptitle("Influence des obstacles (grille de côté fixe)")
    fig.tight_layout()
    fig.savefig(os.path.join(dossier, "courbes_obstacles.png"), dpi=150)
    plt.close(fig)
    print("Courbes écrites dans", dossier)


# ------------------------------- lancement -----------------------------------
if __name__ == "__main__":
    rapide = "--rapide" in sys.argv
    cfg = CONFIG_RAPIDE if rapide else CONFIG_COMPLETE
    dossier = "results_rapide" if rapide else "results"
    rng = random.Random(GRAINE)                              # tirage des couples (s, t)

    lignes = []
    lignes += experience("grille", cfg["grille"],
                         lambda n: grille(n, P_OBSTACLES, graine=GRAINE + n), cfg, rng)
    lignes += experience("geometrique", cfg["geometrique"],
                         lambda n: geometrique(n, DEGRE_MOYEN, graine=GRAINE + n), cfg, rng)
    lignes += experience("obstacles", cfg["obstacles_p"],
                         lambda p: grille(cfg["obstacles_n"], p, graine=GRAINE), cfg, rng)
    ecrire_csv(lignes, dossier)
    tracer(lignes, dossier)