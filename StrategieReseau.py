"""Stratégies de configuration d'un réseau électrique sur un Terrain.

Chaque stratégie implémente ``configurer(t)`` et renvoie le triplet
``(noeud_entree, noeuds, arcs)`` utilisé par la classe ``Reseau``.
"""
import heapq

from Terrain import Terrain, Case

# Coût (M€) d'une case ajoutée au réseau : un noeud + l'arc qui le relie
COUT_CASE = 1.0 + 1.5
COUT_CASE_OBSTACLE = 2.0 + 1.5

Config = tuple[int, dict[int, tuple[int, int]], list[tuple[int, int]]]


def _dimensions(t: Terrain) -> tuple[int, int]:
    h = len(t.cases)
    return h, (len(t.cases[0]) if h else 0)


def _voisins(t: Terrain, case: tuple[int, int]):
    h, w = _dimensions(t)
    i, j = case
    for ni, nj in ((i - 1, j), (i + 1, j), (i, j - 1), (i, j + 1)):
        if 0 <= ni < h and 0 <= nj < w:
            yield ni, nj


def _cout_case(t: Terrain, case: tuple[int, int]) -> float:
    return COUT_CASE_OBSTACLE if t[case[0]][case[1]] == Case.OBSTACLE else COUT_CASE


def _construire(entree: tuple[int, int],
                liaisons: set[tuple[tuple[int, int], tuple[int, int]]]) -> Config:
    """Convertit un ensemble de liaisons entre cases en (noeud_entree, noeuds, arcs).
    Les identifiants sont attribués dans l'ordre de lecture du terrain."""
    cases = {entree}
    for a, b in liaisons:
        cases.update((a, b))
    ids = {c: n for n, c in enumerate(sorted(cases))}
    noeuds = {n: c for c, n in ids.items()}
    arcs = sorted({tuple(sorted((ids[a], ids[b]))) for a, b in liaisons})
    return ids[entree], noeuds, arcs


class StrategieReseau:
    def configurer(self, t: Terrain) -> Config:
        return -1, {}, []


class StrategieReseauManuelle(StrategieReseau):
    """Construction interactive : à chaque tour on affiche le terrain et le
    réseau, l'utilisateur place un noeud puis choisit à quels voisins
    existants le relier. La fonction de saisie est injectable (tests)."""

    def __init__(self, saisie=input, sortie=print):
        self.saisie = saisie
        self.sortie = sortie

    def _afficher(self, t: Terrain, noeuds, arcs, entree_id):
        from Reseau import Reseau  # import local : évite l'import circulaire
        r = Reseau()
        r.noeuds, r.arcs, r.noeud_entree = dict(noeuds), list(arcs), entree_id
        self.sortie("\n".join("".join(l).rstrip() for l in r._grille(t)))

    def configurer(self, t: Terrain) -> Config:
        h, w = _dimensions(t)
        entree = t.get_entree()
        if entree == (-1, -1):
            self.sortie("Le terrain n'a pas d'entrée.")
            return -1, {}, []
        noeuds = {0: entree}
        arcs: list[tuple[int, int]] = []
        ids = {entree: 0}
        self.sortie("Configuration manuelle : le noeud 0 est placé sur l'entrée.")
        self.sortie("Saisir 'ligne colonne' pour ajouter un noeud, 'q' pour terminer.")
        while True:
            self._afficher(t, noeuds, arcs, 0)
            rep = self.saisie("Nouveau noeud (ligne colonne) ou q : ").strip().lower()
            if rep in ("q", "quit", "fin", ""):
                break
            try:
                i, j = (int(x) for x in rep.replace(",", " ").split())
            except ValueError:
                self.sortie("Saisie invalide : deux entiers attendus.")
                continue
            if not (0 <= i < h and 0 <= j < w):
                self.sortie("Case hors du terrain.")
                continue
            if (i, j) in ids:
                self.sortie("Un noeud existe déjà sur cette case.")
                continue
            voisins = [ids[v] for v in _voisins(t, (i, j)) if v in ids]
            if not voisins:
                self.sortie("Aucun noeud voisin : la case doit toucher le réseau.")
                continue
            n = len(noeuds)
            noeuds[n] = (i, j)
            ids[(i, j)] = n
            if len(voisins) == 1:
                choix = voisins
            else:
                rep = self.saisie(f"Relier le noeud {n} à quels voisins {voisins} "
                                  "(ex: '0 3', vide = tous) : ").strip()
                try:
                    choix = [int(x) for x in rep.split()] if rep else voisins
                except ValueError:
                    choix = voisins
                choix = [v for v in choix if v in voisins] or voisins[:1]
            for v in choix:
                arcs.append(tuple(sorted((n, v))))
        return 0, noeuds, arcs


class StrategieReseauCouverture(StrategieReseau):
    """Stratégie naïve n°1 : le réseau couvre tout le terrain (peigne :
    une colonne principale sur l'entrée + toutes les lignes)."""

    def configurer(self, t: Terrain) -> Config:
        h, w = _dimensions(t)
        ei, ej = t.get_entree()
        if ei < 0:
            return -1, {}, []
        liaisons = set()
        for i in range(h - 1):
            liaisons.add(((i, ej), (i + 1, ej)))
        for i in range(h):
            for j in range(w - 1):
                liaisons.add(((i, j), (i, j + 1)))
        return _construire((ei, ej), liaisons)


class StrategieReseauLignes(StrategieReseau):
    """Stratégie naïve n°2 : une colonne principale passant par l'entrée,
    puis, pour chaque ligne contenant des clients, une ligne horizontale
    allant jusqu'au client le plus éloigné. Les obstacles sont ignorés."""

    def configurer(self, t: Terrain) -> Config:
        ei, ej = t.get_entree()
        if ei < 0:
            return -1, {}, []
        clients = t.get_clients()
        liaisons = set()
        lignes = {i for i, _ in clients}
        if lignes:
            haut, bas = min(lignes | {ei}), max(lignes | {ei})
            for i in range(haut, bas):
                liaisons.add(((i, ej), (i + 1, ej)))
        for i in lignes:
            cols = [j for ci, j in clients if ci == i] + [ej]
            for j in range(min(cols), max(cols)):
                liaisons.add(((i, j), (i, j + 1)))
        return _construire((ei, ej), liaisons)


def _dijkstra(t: Terrain, sources: dict[tuple[int, int], float]):
    """Plus courts chemins (coût = somme des coûts des cases traversées)."""
    dist = dict(sources)
    pred = {}
    tas = [(d, c) for c, d in sources.items()]
    heapq.heapify(tas)
    while tas:
        d, c = heapq.heappop(tas)
        if d > dist.get(c, float("inf")):
            continue
        for v in _voisins(t, c):
            nd = d + _cout_case(t, v)
            if nd < dist.get(v, float("inf")):
                dist[v] = nd
                pred[v] = c
                heapq.heappush(tas, (nd, v))
    return dist, pred


class StrategieReseauPlusCourtsChemins(StrategieReseau):
    """Minimise la distance (pondérée) de chaque client à l'entrée :
    arbre des plus courts chemins depuis l'entrée (Dijkstra)."""

    def configurer(self, t: Terrain) -> Config:
        entree = t.get_entree()
        if entree[0] < 0:
            return -1, {}, []
        _, pred = _dijkstra(t, {entree: 0.0})
        liaisons = set()
        for c in t.get_clients():
            while c != entree:
                liaisons.add((pred[c], c))
                c = pred[c]
        return _construire(entree, liaisons)


class StrategieReseauAuto(StrategieReseau):
    """Minimise le coût total du réseau (problème de l'arbre de Steiner,
    NP-difficile). Heuristique gloutonne de Takahashi-Matsuyama :
    on part de l'entrée et, à chaque itération, on raccorde le client le
    moins cher à atteindre depuis l'arbre déjà construit (Dijkstra
    multi-sources). Les obstacles sont traversables mais pénalisés."""

    def configurer(self, t: Terrain) -> Config:
        entree = t.get_entree()
        if entree[0] < 0:
            return -1, {}, []
        arbre = {entree}
        liaisons = set()
        restants = set(t.get_clients()) - arbre
        while restants:
            dist, pred = _dijkstra(t, {c: 0.0 for c in arbre})
            cible = min(restants, key=lambda c: (dist[c], c))
            c = cible
            while c not in arbre:
                liaisons.add((pred[c], c))
                arbre.add(c)
                c = pred[c]
            restants -= arbre
        return _construire(entree, liaisons)


class StrategieReseauOptimale(StrategieReseau):
    """Arbre de Steiner de coût minimal EXACT (algorithme de Dreyfus-Wagner
    adapté aux poids sur les noeuds). Complexité O(3^k.n + 2^k.n.log n) avec
    k = nombre de clients : utilisable tant que k reste petit (MAX_CLIENTS)."""

    MAX_CLIENTS = 12

    def configurer(self, t: Terrain) -> Config:
        entree = t.get_entree()
        if entree[0] < 0:
            return -1, {}, []
        terminaux = [entree] + sorted(set(t.get_clients()))
        k = len(terminaux)
        if k - 1 > self.MAX_CLIENTS:
            return StrategieReseauAuto().configurer(t)
        h, w = _dimensions(t)
        cases = [(i, j) for i in range(h) for j in range(w)]
        poids = {c: _cout_case(t, c) for c in cases}   # noeud + arc vers le parent
        inf = float("inf")
        complet = (1 << k) - 1
        dp = [None] * (1 << k)      # dp[S][c] : coût min d'un arbre reliant S et c
        retour = [None] * (1 << k)  # pour reconstruire l'arbre
        for S in range(1, complet + 1):
            cout = {c: inf for c in cases}
            orig = {}
            if S & (S - 1) == 0:                      # singleton
                c0 = terminaux[S.bit_length() - 1]
                cout[c0] = poids[c0]
                orig[c0] = ("feuille",)
            else:                                     # fusion de deux sous-arbres en c
                A = (S - 1) & S
                while A:
                    B = S ^ A
                    if A < B:
                        dA, dB = dp[A], dp[B]
                        for c in cases:
                            v = dA[c] + dB[c] - poids[c]
                            if v < cout[c]:
                                cout[c] = v
                                orig[c] = ("fusion", A, B)
                    A = (A - 1) & S
            tas = [(v, c) for c, v in cout.items() if v < inf]
            heapq.heapify(tas)
            while tas:                                # extension par Dijkstra
                d, c = heapq.heappop(tas)
                if d > cout[c]:
                    continue
                for v in _voisins(t, c):
                    nd = d + poids[v]
                    if nd < cout[v]:
                        cout[v] = nd
                        orig[v] = ("chemin", c)
                        heapq.heappush(tas, (nd, v))
            dp[S], retour[S] = cout, orig

        liaisons = set()
        pile = [(complet, entree)]
        while pile:
            S, c = pile.pop()
            o = retour[S][c]
            if o[0] == "chemin":
                liaisons.add((o[1], c))
                pile.append((S, o[1]))
            elif o[0] == "fusion":
                pile.extend([(o[1], c), (o[2], c)])
        return _construire(entree, liaisons)
