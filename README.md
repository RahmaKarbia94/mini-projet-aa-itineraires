# Calcul d'itinéraires dans un réseau routier

Mini-projet d'Algorithmique avancée, Mastère GTM1, ENISO, 2026-2027.
Auteur : Rahma KARBIA. Enseignante : Rim Ayari.

Comparaison de trois algorithmes de plus court chemin, implémentés de zéro :
- **Dijkstra** avec tas binaire ;
- **A\*** avec l'heuristique « distance à vol d'oiseau » (admissible et cohérente) ;
- **Dijkstra bidirectionnel** (bonus).

Contrainte respectée : aucune bibliothèque d'algorithmique de graphes
(ni `heapq`, ni `networkx`). Bibliothèque standard uniquement (`math`, `random`,
`time`, `csv`, `os`, `sys`) ; `matplotlib` sert **seulement** à tracer les courbes.

## Contenu du dépôt

| Fichier | Rôle |
|---|---|
| `graph.py` | Graphe orienté pondéré G = (X, U) : liste d'adjacence + coordonnées |
| `heap.py` | Tas binaire min (`inserer`, `extraire_min`, `minimum`) |
| `dijkstra.py` | Dijkstra avec tas binaire |
| `astar.py` | A\* (priorité = d(u) + distance à vol d'oiseau jusqu'à la destination) |
| `bidir.py` | Dijkstra bidirectionnel (bonus) |
| `generate.py` | Grilles avec obstacles, graphes géométriques aléatoires |
| `tests.py` | Tests automatiques (12 tests) |
| `benchmark.py` | Mesures (sommets visités, temps par requête) et courbes |
| `analyse_bidir.py` | Analyse : pourquoi le bidirectionnel visite ~65-70 % des sommets de Dijkstra et non 50 % |
| `results/` | `resultats.csv`, courbes PNG (`benchmark.py`), `analyse_bidir.txt` (`analyse_bidir.py`) |
| `requirements.txt` | `matplotlib` (courbes uniquement) |

| `requirements.txt` | `matplotlib` (courbes uniquement) |

## Installation et utilisation

Testé avec Python 3.12 (syntaxe compatible avec Python 3.8 et plus).

```bash
git clone https://github.com/RahmaKarbia94/mini-projet-aa-itineraires
cd mini-projet-aa-itineraires
pip install -r requirements.txt     # uniquement pour les courbes

python tests.py                     # attendu : 12/12 tests réussis
python benchmark.py --rapide        # vérification en quelques secondes (results_rapide/)
python benchmark.py                 # mesures complètes (results/), quelques minutes
python benchmark.py --courbes        # retrace les courbes depuis results/resultats.csv (sans remesurer)
python analyse_bidir.py             # analyse du rapport de visites du bidirectionnel
```

Chaque module contient une démonstration (`python dijkstra.py`, `python astar.py`,
`python bidir.py`, `python heap.py`, `python graph.py`, `python generate.py`).

Exemple d'utilisation :

```python
from generate import grille, plus_grande_composante
from dijkstra import dijkstra
from astar import astar
from bidir import bidir

G = grille(50, 0.2, graine=1)                  # grille 50x50, 20 % d'obstacles
comp = plus_grande_composante(G)
s, t = comp[0], comp[-1]
for algo in (dijkstra, astar, bidir):
    distance, chemin, nb_visites = algo(G, s, t)
    print(algo.__name__, distance, len(chemin), nb_visites)
```

## Conventions

- **Interface commune** : `algo(G, s, t)` renvoie `(distance, chemin, nb_visites)`
  (`distance = inf` et `chemin = []` si t est inaccessible).
- **Sommet visité** : sommet retiré de la file de priorité **et finalisé**
  (les entrées périmées ignorées ne comptent pas). Pour le bidirectionnel,
  `nb_visites` somme les deux recherches (un sommet visité par les deux compte deux fois).
- **File de priorité** : le tas contient des tuples `(clé, sommet)`.
  Pas de « diminution de clé » : on réinsère et on ignore les entrées périmées
  (suppression paresseuse).
- **Poids des arcs** : `poids >= distance à vol d'oiseau` (facteur dans [1 ; 1,3[), donc
  l'heuristique de A\* est admissible et cohérente. `tests.py` le vérifie.
- **Graphes symétriques** (route à double sens) : requis par `bidir.py`.

## Complexité

| Algorithme | Pire cas | Remarque |
|---|---|---|
| Tas binaire | `inserer`, `extraire_min` : O(log n) | hauteur ⌊log₂ n⌋ |
| Dijkstra | O((V + E) log V) | au plus E insertions, file de taille ≤ E |
| A\* | O((V + E) log V) | h calculée en O(1) ; gain mesuré en sommets visités |
| Bidirectionnel | O((V + E) log V) | ≈ moitié moins de sommets visités en pratique |

Les preuves (correction de Dijkstra, admissibilité et cohérence de h, arrêt du
bidirectionnel) sont dans le rapport.

## Reproductibilité

Graine de base `GRAINE = 2026` dans `benchmark.py` ; une graine par instance.
Mêmes couples (s, t) pour les trois algorithmes (tirés dans la plus grande
composante connexe). Temps : meilleur de 3 essais par requête, puis médiane sur
100 requêtes. Les distances des trois algorithmes sont comparées à chaque requête.
Les nombres de sommets visités sont identiques d'une exécution à l'autre ; les
temps varient légèrement selon la machine.

## Résultats

Résultats complets : `results/resultats.csv` ; courbes : `results/courbes_*.png`.
Extrait (Windows, Python 3.12 ; 100 requêtes par instance ; visites = moyenne, temps = médiane) :

| Famille | V | Algorithme | Visites (moy.) | Temps médian (ms) |
|---|---|---|---|---|
| Grille (20 % d'obstacles) | 20495 | Dijkstra | 10329.5 | 24.87 |
| | | A\* | 3558.2 | 8.55 |
| | | Bidirectionnel | 6799.3 | 17.62 |
| Géométrique (degré ≈ 8) | 20000 | Dijkstra | 9688.9 | 38.80 |
| | | A\* | 2405.9 | 10.29 |
| | | Bidirectionnel | 6624.2 | 33.84 |

## Limites

Mesures en Python interprété (constantes élevées) sur une seule machine ;
instances synthétiques, pas un réseau routier réel ; heuristique euclidienne
dépendante de la géométrie ; bidirectionnel limité aux graphes symétriques.