from enum import Enum


class Case(Enum):
    VIDE = 0
    OBSTACLE = 1
    CLIENT = 2
    ENTREE = 4


# Correspondance caractère du fichier -> type de case
CARACTERES = {
    "~": Case.VIDE,
    "C": Case.CLIENT,
    "E": Case.ENTREE,
    " ": Case.OBSTACLE,
}

# Correspondance type de case -> caractère affiché dans le terminal
SYMBOLES = {
    Case.VIDE: "~",
    Case.CLIENT: "C",
    Case.ENTREE: "E",
    Case.OBSTACLE: "X",
}


class Terrain:
    def __init__(self):
        self.largeur = 0
        self.hauteur = 0
        self.cases = []

    def charger(self, fichier):
        """Lit un fichier texte décrivant un terrain.

        Chaque caractère correspond à une case : '~' vide, 'C' client,
        'E' entrée, ' ' (ou tout autre caractère) obstacle. Les lignes plus
        courtes que la plus longue sont complétées par des obstacles.
        """
        self.cases = []
        with open(fichier, "r", encoding="utf-8") as f:
            for ligne in f:
                # Correctif : on retire uniquement le saut de ligne
                # (l'ancien [:-1] supprimait un vrai caractère sur la
                # dernière ligne si le fichier ne finissait pas par '\n').
                ligne = ligne.rstrip("\r\n")
                self.cases.append([CARACTERES.get(c, Case.OBSTACLE) for c in ligne])
        ligne_max = max((len(l) for l in self.cases), default=0)
        for l in self.cases:
            l.extend([Case.OBSTACLE] * (ligne_max - len(l)))
        self.largeur = ligne_max
        self.hauteur = len(self.cases)

    def __getitem__(self, l):
        return self.cases[l]

    def get_clients(self) -> list[tuple[int, int]]:
        clients = []
        for i, l in enumerate(self.cases):
            for j, c in enumerate(l):
                if c == Case.CLIENT:
                    clients.append((i, j))
        return clients

    def get_entree(self) -> tuple[int, int]:
        for i, l in enumerate(self.cases):
            for j, c in enumerate(l):
                if c == Case.ENTREE:
                    return (i, j)
        return (-1, -1)

    def __str__(self) -> str:
        return "\n".join("".join(SYMBOLES[c] for c in l) for l in self.cases)

    def afficher(self):
        # Correctif : l'ancienne version imprimait un espace parasite après
        # chaque case qui n'était pas l'entrée (structure if/else erronée).
        print(self)
