import argparse

from Terrain import Terrain
from Reseau import Reseau
from StrategieReseau import (StrategieReseauAuto, StrategieReseauManuelle,
                             StrategieReseauCouverture, StrategieReseauLignes,
                             StrategieReseauPlusCourtsChemins,
                             StrategieReseauOptimale)

STRATEGIES = {
    "auto": StrategieReseauAuto,
    "couverture": StrategieReseauCouverture,
    "lignes": StrategieReseauLignes,
    "chemins": StrategieReseauPlusCourtsChemins,
    "optimale": StrategieReseauOptimale,
    "manuelle": StrategieReseauManuelle,
}


def executer(terrain: Terrain, nom: str, image: str | None = None) -> Reseau:
    reseau = Reseau()
    reseau.set_strategie(STRATEGIES[nom]())
    reseau.configurer(terrain)
    print(f"======= Stratégie {nom}")
    if reseau.valider_reseau() and reseau.valider_distribution(terrain):
        print("Configuration valide trouvée")
        print(f"Noeuds : {len(reseau.noeuds)}  Arcs : {len(reseau.arcs)}  "
              f"Coût : {reseau.calculer_cout(terrain)}M€")
        reseau.afficher_avec_terrain(terrain)
        if image:
            from Rendu import dessiner
            dessiner(terrain, reseau, image,
                     titre=f"{nom} - {reseau.calculer_cout(terrain)} M€")
            print(f"Image enregistrée : {image}")
    else:
        print("Pas de configuration valide trouvée.")
    return reseau


def main(argv=None):
    p = argparse.ArgumentParser(description="PowerGrid : optimisation d'un réseau électrique")
    p.add_argument("terrain", nargs="?", default="terrains/t1.txt")
    p.add_argument("-s", "--strategie", choices=list(STRATEGIES) + ["toutes"], default="auto")
    p.add_argument("-i", "--image", help="enregistre le résultat dans une image PNG")
    args = p.parse_args(argv)

    terrain = Terrain()
    terrain.charger(args.terrain)
    print("Terrain chargé :")
    terrain.afficher()

    noms = [n for n in STRATEGIES if n != "manuelle"] if args.strategie == "toutes" else [args.strategie]
    for nom in noms:
        image = None
        if args.image:
            image = args.image if len(noms) == 1 else args.image.replace(".png", f"_{nom}.png")
        executer(terrain, nom, image)


if __name__ == "__main__":
    main()
