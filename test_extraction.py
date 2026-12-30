import unittest
from verifier_resultats import compute_scores, parser, verifier


class TestExtraction(unittest.TestCase):
    def score(self, texte):
        return compute_scores({"total_ttc": 1200.5}, parser(texte), texte)

    def test_markdown(self):
        resultat = self.score('```json\n{"total_ttc":1200.5}\n```')
        self.assertEqual(resultat["JSON brut strict"], 0)
        self.assertEqual(resultat["JSON après nettoyage"], 1)
        self.assertEqual(resultat["Facture exacte"], 1)

    def test_nombre_francais(self):
        self.assertEqual(self.score('{"total_ttc":"1 200,50"}')["Facture exacte"], 1)

    def test_rejet(self):
        for entree in ("invalide", "{}", '{"total_ttc":NaN}', '[]'):
            self.assertEqual(self.score(entree)["Facture exacte"], 0)

    def test_champ_en_trop(self):
        self.assertEqual(self.score('{"total_ttc":1200.5,"extra":0}')["Champs exacts"], 0.5)

    def test_resultats_enregistres(self):
        verifier()


if __name__ == "__main__":
    unittest.main()
