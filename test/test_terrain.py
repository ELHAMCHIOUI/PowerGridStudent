import os
import tempfile
import unittest
import xmlrunner

from Terrain import Terrain, Case


class TestTerrain(unittest.TestCase):

    def _fichier_temp(self, contenu: str) -> str:
        f = tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False, encoding="utf-8")
        f.write(contenu)
        f.close()
        self.addCleanup(os.remove, f.name)
        return f.name

    def test_chargement(self):
        t = Terrain()
        t.charger("terrains/t1.txt")
        self.assertEqual(t.hauteur, 10)
        self.assertEqual(t.largeur, 21)
        self.assertEqual(len(t.cases), 10)
        for ligne in t.cases:
            self.assertEqual(len(ligne), 21)
        self.assertEqual(t.get_entree(), (9, 17))
        self.assertEqual(sorted(t.get_clients()), [(2, 10), (4, 17), (7, 6)])
        self.assertEqual(t[1][2], Case.OBSTACLE)
        self.assertEqual(t[0][0], Case.VIDE)

    def test_chargement_types_de_cases(self):
        chemin = self._fichier_temp("~C\nE \n")
        t = Terrain()
        t.charger(chemin)
        self.assertEqual(t.cases, [[Case.VIDE, Case.CLIENT],
                                   [Case.ENTREE, Case.OBSTACLE]])

    def test_chargement_sans_saut_de_ligne_final(self):
        # Régression : le dernier caractère ne doit pas être perdu
        chemin = self._fichier_temp("~~\n~C")
        t = Terrain()
        t.charger(chemin)
        self.assertEqual(t[1][1], Case.CLIENT)
        self.assertEqual(t.largeur, 2)

    def test_chargement_lignes_inegales(self):
        chemin = self._fichier_temp("~~~\n~\n")
        t = Terrain()
        t.charger(chemin)
        self.assertEqual(t.largeur, 3)
        self.assertEqual(t[1], [Case.VIDE, Case.OBSTACLE, Case.OBSTACLE])

    def test_rechargement_remplace_terrain(self):
        t = Terrain()
        t.charger("terrains/t1.txt")
        t.charger("terrains/t2.txt")
        self.assertEqual(t.get_entree(), (5, 4))
        self.assertEqual(len(t.get_clients()), 7)

    def test_get_entree(self):
        t = Terrain()
        t.cases = [
                [Case.VIDE, Case.VIDE, Case.ENTREE],
                [Case.CLIENT, Case.CLIENT, Case.CLIENT],
        ]
        entree = t.get_entree()
        self.assertIsNotNone(entree)
        self.assertEqual(entree[0], 0)
        self.assertEqual(entree[1], 2)

    def test_get_entree_absente(self):
        t = Terrain()
        t.cases = [[Case.VIDE, Case.CLIENT]]
        self.assertEqual(t.get_entree(), (-1, -1))

    def test_get_clients(self):
        t = Terrain()
        t.cases = [
                [Case.ENTREE, Case.CLIENT],
                [Case.CLIENT, Case.OBSTACLE],
        ]
        self.assertEqual(t.get_clients(), [(0, 1), (1, 0)])

    def test_accesseur(self):
        t = Terrain()
        t.cases = [
                [Case.ENTREE, Case.VIDE, Case.VIDE],
                [Case.CLIENT, Case.CLIENT, Case.CLIENT],
        ]
        self.assertEqual(t[0][0], Case.ENTREE)
        self.assertEqual(t[0][1], Case.VIDE)
        self.assertEqual(t[1][2], Case.CLIENT)

    def test_affichage(self):
        t = Terrain()
        t.cases = [[Case.ENTREE, Case.OBSTACLE], [Case.CLIENT, Case.VIDE]]
        self.assertEqual(str(t), "EX\nC~")


if __name__ == "__main__":
    unittest.main(testRunner=xmlrunner.XMLTestRunner(output="test-reports"))
