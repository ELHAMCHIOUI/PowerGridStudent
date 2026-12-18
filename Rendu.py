"""Affichage graphique d'un terrain et d'un réseau dans une image PNG (Pillow)."""
from PIL import Image, ImageDraw, ImageFont

from Terrain import Terrain, Case

COULEURS = {
    Case.VIDE: (236, 240, 232),
    Case.OBSTACLE: (214, 69, 65),
    Case.CLIENT: (52, 120, 207),
    Case.ENTREE: (46, 160, 67),
}
COULEUR_LIGNE = (30, 30, 30)
COULEUR_GRILLE = (200, 200, 200)


def dessiner(t: Terrain, reseau=None, fichier: str = "reseau.png",
             taille_case: int = 32, titre: str | None = None) -> str:
    """Dessine le terrain (et le réseau s'il est fourni) et enregistre un PNG."""
    h = len(t.cases)
    w = len(t.cases[0]) if h else 0
    bandeau = 28 if titre else 0
    img = Image.new("RGB", (w * taille_case, h * taille_case + bandeau), "white")
    d = ImageDraw.Draw(img)
    if titre:
        try:
            police = ImageFont.truetype("DejaVuSans.ttf", 15)
        except OSError:  # police absente : la police par défaut n'a pas le symbole €
            police, titre = ImageFont.load_default(), titre.replace("€", "EUR")
        d.text((8, 6), titre, fill=(0, 0, 0), font=police)

    def centre(i, j):
        return (j * taille_case + taille_case // 2,
                bandeau + i * taille_case + taille_case // 2)

    for i, ligne in enumerate(t.cases):
        for j, c in enumerate(ligne):
            x0, y0 = j * taille_case, bandeau + i * taille_case
            d.rectangle([x0, y0, x0 + taille_case - 1, y0 + taille_case - 1],
                        fill=COULEURS[c], outline=COULEUR_GRILLE)

    if reseau is not None:
        ep = max(2, taille_case // 8)
        for a, b in reseau.arcs:
            d.line([centre(*reseau.noeuds[a]), centre(*reseau.noeuds[b])],
                   fill=COULEUR_LIGNE, width=ep)
        r = max(3, taille_case // 6)
        for n, (i, j) in reseau.noeuds.items():
            x, y = centre(i, j)
            rayon = r * 2 if n == reseau.noeud_entree else r
            d.ellipse([x - rayon, y - rayon, x + rayon, y + rayon],
                      fill=(255, 215, 0) if n == reseau.noeud_entree else COULEUR_LIGNE)
    img.save(fichier)
    return fichier
