from collections import deque

from Terrain import Terrain, Case
from StrategieReseau import StrategieReseau, StrategieReseauAuto


# Coûts du cahier des charges (en M€)
COUT_ARC = 1.5
COUT_NOEUD = 1.0
COUT_NOEUD_OBSTACLE = 2.0


class Reseau:
    def __init__(self):
        self.strat = StrategieReseauAuto()
        self.noeuds = {}
        self.arcs = []

        self.noeud_entree = -1

    def definir_entree(self, n: int) -> None:
        if n in self.noeuds.keys():
            self.noeud_entree = n
        else:
            self.noeud_entree = -1

    def ajouter_noeud(self, n: int, coords: tuple[int, int]) -> bool:
        """Ajoute le noeud n s'il s'agit d'un entier positif non déjà utilisé."""
        if not isinstance(n, int) or isinstance(n, bool) or n < 0:
            return False
        if n in self.noeuds:
            return False
        self.noeuds[n] = coords
        return True

    def ajouter_arc(self, n1: int, n2: int) -> bool:
        """Relie deux noeuds existants, distincts et pas encore reliés."""
        if n1 > n2:
            n1, n2 = n2, n1
        if n1 == n2:
            return False
        if n1 not in self.noeuds.keys() or n2 not in self.noeuds.keys():
            return False
        if (n1, n2) in self.arcs:
            return False
        self.arcs.append((n1, n2))
        return True

    def set_strategie(self, strat: StrategieReseau):
        self.strat = strat

    def _voisins(self) -> dict[int, list[int]]:
        adj = {n: [] for n in self.noeuds}
        for a, b in self.arcs:
            if a in adj and b in adj:
                adj[a].append(b)
                adj[b].append(a)
        return adj

    def noeuds_connectes(self) -> set[int]:
        """Parcours en largeur depuis le noeud d'entrée."""
        if self.noeud_entree not in self.noeuds:
            return set()
        adj = self._voisins()
        vus = {self.noeud_entree}
        file = deque([self.noeud_entree])
        while file:
            n = file.popleft()
            for v in adj[n]:
                if v not in vus:
                    vus.add(v)
                    file.append(v)
        return vus

    def valider_reseau(self) -> bool:
        """Un réseau est valide si chacun de ses noeuds est relié à l'entrée."""
        if self.noeud_entree not in self.noeuds:
            return False
        return self.noeuds_connectes() == set(self.noeuds.keys())

    def valider_distribution(self, t: Terrain) -> bool:
        """Vérifie que chaque client du terrain est sur un noeud relié à l'entrée,
        et que le noeud d'entrée est bien placé sur la case d'entrée."""
        if self.noeud_entree not in self.noeuds:
            return False
        if t[self.noeuds[self.noeud_entree][0]][self.noeuds[self.noeud_entree][1]] != Case.ENTREE:
            return False
        cases_alimentees = {self.noeuds[n] for n in self.noeuds_connectes()}
        return all(c in cases_alimentees for c in t.get_clients())

    def configurer(self, t: Terrain):
        self.noeud_entree, self.noeuds, self.arcs = self.strat.configurer(t)

    def _grille(self, t: Terrain | None = None) -> list[list[str]]:
        """Construit une grille de caractères : noeuds aux positions (2i, 2j),
        arcs sur les positions intermédiaires ('-' horizontal, '|' vertical)."""
        if t is not None:
            h, w = len(t.cases), len(t.cases[0]) if t.cases else 0
        else:
            coords = list(self.noeuds.values()) or [(0, 0)]
            h = max(c[0] for c in coords) + 1
            w = max(c[1] for c in coords) + 1
        g = [[" "] * (2 * w - 1) for _ in range(2 * h - 1)]
        if t is not None:
            symb = {Case.VIDE: ".", Case.OBSTACLE: "X", Case.CLIENT: "C", Case.ENTREE: "E"}
            for i, l in enumerate(t.cases):
                for j, c in enumerate(l):
                    g[2 * i][2 * j] = symb[c]
        for n, (i, j) in self.noeuds.items():
            courant = g[2 * i][2 * j]
            if n == self.noeud_entree:
                g[2 * i][2 * j] = "E"
            elif courant in ("C",):
                g[2 * i][2 * j] = "C"
            elif courant == "X":
                g[2 * i][2 * j] = "T"   # pylône sur obstacle
            else:
                g[2 * i][2 * j] = "o"
        for a, b in self.arcs:
            (i1, j1), (i2, j2) = self.noeuds[a], self.noeuds[b]
            if abs(i1 - i2) + abs(j1 - j2) != 1:
                continue  # arc non représentable (cases non voisines)
            g[i1 + i2][j1 + j2] = "-" if i1 == i2 else "|"
        return g

    def __str__(self) -> str:
        if not self.noeuds:
            return "(réseau vide)"
        return "\n".join("".join(l).rstrip() for l in self._grille())

    def afficher(self) -> None:
        print(self)

    def afficher_avec_terrain(self, t: Terrain) -> None:
        print("\n".join("".join(l).rstrip() for l in self._grille(t)))

    def calculer_cout(self, t: Terrain) -> float:
        cout = COUT_ARC * len(self.arcs)
        for i, j in self.noeuds.values():
            cout += COUT_NOEUD_OBSTACLE if t[i][j] == Case.OBSTACLE else COUT_NOEUD
        return cout
