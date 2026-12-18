
import unittest
import xmlrunner

from Reseau import Reseau
from Terrain import Terrain, Case

class TestReseau(unittest.TestCase):

    def test_definition_entree(self):
        r = Reseau()
        self.assertEqual(r.noeud_entree, -1)
        r.ajouter_noeud(0, (0, 0))
        r.ajouter_noeud(1, (1, 1))

        # entrée valide
        r.definir_entree(1)
        self.assertEqual(r.noeud_entree, 1)
        r.definir_entree(0)
        self.assertEqual(r.noeud_entree, 0)

        # noeud inexistant -> l'entrée est réinitialisée à -1
        r.definir_entree(2)
        self.assertEqual(r.noeud_entree, -1)

    def test_ajout_noeud(self):
        r = Reseau()
        self.assertTrue(r.ajouter_noeud(0, (0, 0)))
        self.assertTrue(r.ajouter_noeud(5, (2, 3)))
        self.assertEqual(r.noeuds, {0: (0, 0), 5: (2, 3)})

        # clé négative -> refusée
        self.assertFalse(r.ajouter_noeud(-1, (1, 1)))
        self.assertNotIn(-1, r.noeuds)

        # clé déjà existante -> refusée, coordonnées inchangées
        self.assertFalse(r.ajouter_noeud(0, (9, 9)))
        self.assertEqual(r.noeuds[0], (0, 0))
        self.assertEqual(len(r.noeuds), 2)

    def test_ajout_arc(self):
        r = Reseau()
        r.ajouter_noeud(0, (0, 0))
        r.ajouter_noeud(1, (0, 1))
        r.ajouter_noeud(2, (1, 0))

        # arc valide (ordre inversé -> normalisé)
        self.assertTrue(r.ajouter_arc(1, 0))
        self.assertIn((0, 1), r.arcs)

        # pas de doublon, dans un sens comme dans l'autre
        self.assertFalse(r.ajouter_arc(0, 1))
        self.assertFalse(r.ajouter_arc(1, 0))
        self.assertEqual(len(r.arcs), 1)

        # noeud inexistant -> ignoré
        self.assertFalse(r.ajouter_arc(0, 3))
        # boucle sur soi-même -> ignorée
        self.assertFalse(r.ajouter_arc(2, 2))
        self.assertEqual(r.arcs, [(0, 1)])

    def test_validation_sans_entree(self):
        r = Reseau()
        r.ajouter_noeud(0, (0, 0))
        self.assertFalse(r.valider_reseau())

    def test_validation_noeud_unique(self):
        r = Reseau()
        r.ajouter_noeud(0, (0, 0))
        r.definir_entree(0)
        self.assertTrue(r.valider_reseau())

    def test_distribution_entree_mal_placee(self):
        r = Reseau()
        r.ajouter_noeud(0, (0, 1))
        r.ajouter_noeud(1, (1, 1))
        r.ajouter_arc(0, 1)
        r.definir_entree(0)
        t = Terrain()
        t.cases = [[Case.ENTREE, Case.VIDE],
                   [Case.VIDE, Case.CLIENT]]
        self.assertTrue(r.valider_reseau())
        self.assertFalse(r.valider_distribution(t))

    def test_calcul_cout(self):
        r = Reseau()
        r.ajouter_noeud(0, (0, 0))
        r.ajouter_noeud(1, (0, 1))
        r.ajouter_noeud(2, (1, 1))
        r.ajouter_arc(0, 1)
        r.ajouter_arc(1, 2)
        t = Terrain()
        t.cases = [[Case.ENTREE, Case.OBSTACLE],
                   [Case.VIDE, Case.CLIENT]]
        # 2 arcs * 1.5 + 2 noeuds normaux * 1 + 1 noeud sur obstacle * 2
        self.assertAlmostEqual(r.calculer_cout(t), 7.0)

    def test_affichage(self):
        r = Reseau()
        r.ajouter_noeud(0, (0, 0))
        r.ajouter_noeud(1, (0, 1))
        r.ajouter_noeud(2, (1, 1))
        r.ajouter_arc(0, 1)
        r.ajouter_arc(1, 2)
        r.definir_entree(0)
        self.assertEqual(str(r), "E-o\n  |\n  o")
        self.assertEqual(str(Reseau()), "(réseau vide)")

    def test_validation_correcte(self):
        r = Reseau()
        r.noeuds[0] = (0, 0)
        r.noeud_entree = 0

        r.noeuds[1] = (1, 0)
        r.arcs.append((0, 1))

        r.noeuds[2] = (0, 1)
        r.arcs.append((0, 2))

        r.noeuds[3] = (0, 2)
        r.arcs.append((2, 3))

        r.noeuds[4] = (1, 2)
        r.arcs.append((3, 4))

        self.assertTrue(r.valider_reseau())

    def test_validation_incorrecte(self):
        r = Reseau()
        r.noeuds[0] = (0, 0)
        r.noeud_entree = 0

        r.noeuds[1] = (1, 0)
        r.arcs.append((0, 1))

        r.noeuds[2] = (0, 1)
        r.arcs.append((0, 2))

        r.noeuds[3] = (0, 2)
        r.arcs.append((2, 3))

        r.noeuds[4] = (1, 2)

        self.assertFalse(r.valider_reseau())

    def test_distribution_correcte(self):
        r = Reseau()

        r.noeuds[0] = (0, 0)
        r.noeud_entree = 0

        r.noeuds[1] = (1, 0)
        r.arcs.append((0, 1))

        r.noeuds[2] = (0, 1)
        r.arcs.append((0, 2))

        r.noeuds[3] = (0, 2)
        r.arcs.append((2, 3))

        r.noeuds[4] = (1, 2)
        r.arcs.append((3, 4))

        t = Terrain()
        t.cases = [
                [Case.ENTREE, Case.VIDE, Case.VIDE],
                [Case.CLIENT, Case.VIDE, Case.CLIENT],
        ]

        self.assertTrue(r.valider_distribution(t))

    def test_distribution_incorrecte(self):
        r = Reseau()
        r.noeuds[0] = (0, 0)
        r.noeud_entree = 0

        r.noeuds[1] = (1, 0)
        r.arcs.append((0, 1))

        r.noeuds[2] = (0, 1)
        r.arcs.append((0, 2))

        r.noeuds[3] = (0, 2)
        r.arcs.append((2, 3))

        r.noeuds[4] = (1, 2)
        r.arcs.append((3, 4))

        t = Terrain()
        t.cases = [
                [Case.ENTREE, Case.VIDE, Case.VIDE],
                [Case.CLIENT, Case.CLIENT, Case.CLIENT],
        ]

        self.assertFalse(r.valider_distribution(t))

if __name__ == "__main__":
    unittest.main(testRunner=xmlrunner.XMLTestRunner(output="test-reports"))

