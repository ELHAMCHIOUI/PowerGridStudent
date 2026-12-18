import os
import tempfile
import unittest
import xmlrunner

from Terrain import Terrain, Case
from Reseau import Reseau
from StrategieReseau import (StrategieReseauAuto, StrategieReseauManuelle,
                             StrategieReseauCouverture, StrategieReseauLignes,
                             StrategieReseauPlusCourtsChemins,
                             StrategieReseauOptimale)

TERRAINS = ["terrains/t1.txt", "terrains/t2.txt"]
AUTOMATIQUES = [StrategieReseauAuto, StrategieReseauOptimale, StrategieReseauCouverture,
                StrategieReseauLignes, StrategieReseauPlusCourtsChemins]


def charger(fichier):
    t = Terrain()
    t.charger(fichier)
    return t


class TestStrategiesReseau(unittest.TestCase):

    def test_config_auto(self):
        r = Reseau()
        r.set_strategie(StrategieReseauAuto())

        t = Terrain()
        t.charger("terrains/t1.txt")
        r.configurer(t)

        self.assertTrue(r.valider_reseau())
        self.assertTrue(r.valider_distribution(t))

        t.charger("terrains/t2.txt")
        r.configurer(t)

        self.assertTrue(r.valider_reseau())
        self.assertTrue(r.valider_distribution(t))

    def test_toutes_strategies_valides(self):
        for strat in AUTOMATIQUES:
            for f in TERRAINS:
                with self.subTest(strategie=strat.__name__, terrain=f):
                    t = charger(f)
                    r = Reseau()
                    r.set_strategie(strat())
                    r.configurer(t)
                    self.assertTrue(r.valider_reseau())
                    self.assertTrue(r.valider_distribution(t))
                    # Chaque arc relie deux cases voisines
                    for a, b in r.arcs:
                        (i1, j1), (i2, j2) = r.noeuds[a], r.noeuds[b]
                        self.assertEqual(abs(i1 - i2) + abs(j1 - j2), 1)

    def test_arbre_sans_cycle(self):
        for strat in (StrategieReseauAuto, StrategieReseauOptimale,
                      StrategieReseauPlusCourtsChemins,
                      StrategieReseauLignes):
            for f in TERRAINS:
                with self.subTest(strategie=strat.__name__, terrain=f):
                    r = Reseau()
                    r.set_strategie(strat())
                    r.configurer(charger(f))
                    self.assertEqual(len(r.arcs), len(r.noeuds) - 1)

    def test_auto_moins_chere(self):
        for f in TERRAINS:
            t = charger(f)
            couts = {}
            for strat in AUTOMATIQUES:
                r = Reseau()
                r.set_strategie(strat())
                r.configurer(t)
                couts[strat] = r.calculer_cout(t)
            with self.subTest(terrain=f):
                self.assertEqual(couts[StrategieReseauOptimale], min(couts.values()))
                self.assertLessEqual(couts[StrategieReseauAuto], couts[StrategieReseauLignes])

    def test_auto_evite_obstacle(self):
        # Deux chemins de même longueur : l'un traverse un obstacle (pénalisé),
        # l'autre non. La stratégie doit choisir le second.
        t = Terrain()
        t.cases = [[Case.ENTREE, Case.VIDE, Case.VIDE],
                   [Case.OBSTACLE, Case.VIDE, Case.VIDE],
                   [Case.CLIENT, Case.VIDE, Case.VIDE]]
        t.cases[2][0] = Case.VIDE
        t.cases[2][1] = Case.CLIENT
        r = Reseau()
        r.configurer(t)
        self.assertTrue(r.valider_distribution(t))
        self.assertNotIn((1, 0), r.noeuds.values())
        self.assertEqual(r.calculer_cout(t), 4 * 1 + 3 * 1.5)

    def test_auto_client_unique_ligne_droite(self):
        t = Terrain()
        t.cases = [[Case.ENTREE, Case.VIDE, Case.VIDE, Case.CLIENT]]
        r = Reseau()
        r.configurer(t)
        self.assertEqual(len(r.noeuds), 4)
        self.assertEqual(len(r.arcs), 3)

    def test_optimale_petit_cas(self):
        # Clients aux deux extrémités : l'optimum est la ligne droite complète
        t = Terrain()
        t.cases = [[Case.CLIENT, Case.VIDE, Case.ENTREE, Case.VIDE, Case.CLIENT]]
        r = Reseau()
        r.set_strategie(StrategieReseauOptimale())
        r.configurer(t)
        self.assertEqual(r.calculer_cout(t), 5 * 1 + 4 * 1.5)

    def test_terrain_sans_entree(self):
        t = Terrain()
        t.cases = [[Case.VIDE, Case.CLIENT]]
        for strat in AUTOMATIQUES:
            with self.subTest(strategie=strat.__name__):
                self.assertEqual(strat().configurer(t), (-1, {}, []))

    def test_manuelle(self):
        t = Terrain()
        t.cases = [[Case.ENTREE, Case.VIDE],
                   [Case.CLIENT, Case.CLIENT]]
        reponses = iter(["1 0",        # noeud 1 sous l'entrée (1 seul voisin)
                         "5 5",        # hors terrain -> refusé
                         "abc",        # invalide -> refusé
                         "0 1",        # noeud 2 à droite de l'entrée
                         "1 1",        # noeud 3 : voisins 1 et 2
                         "1",          # ... relié seulement au noeud 1
                         "q"])
        strat = StrategieReseauManuelle(saisie=lambda _: next(reponses),
                                        sortie=lambda *a, **k: None)
        r = Reseau()
        r.set_strategie(strat)
        r.configurer(t)
        self.assertEqual(r.noeud_entree, 0)
        self.assertEqual(r.noeuds, {0: (0, 0), 1: (1, 0), 2: (0, 1), 3: (1, 1)})
        self.assertEqual(sorted(r.arcs), [(0, 1), (0, 2), (1, 3)])
        self.assertTrue(r.valider_reseau())
        self.assertTrue(r.valider_distribution(t))

    def test_rendu_image(self):
        from Rendu import dessiner
        t = charger("terrains/t1.txt")
        r = Reseau()
        r.configurer(t)
        chemin = os.path.join(tempfile.mkdtemp(), "r.png")
        dessiner(t, r, chemin, taille_case=10)
        self.assertTrue(os.path.getsize(chemin) > 0)


if __name__ == "__main__":
    unittest.main(testRunner=xmlrunner.XMLTestRunner(output="test-reports"))
