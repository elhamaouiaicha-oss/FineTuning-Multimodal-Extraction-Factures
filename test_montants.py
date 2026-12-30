import unittest
from controle_montants import anomalies, verifier_lignes


class TestMontants(unittest.TestCase):
    def test_arrondi_centime(self):
        ligne = dict(quantite=3, prix_unitaire_ht="1.335", montant_ht="4.01")
        self.assertEqual(anomalies({"lignes": [ligne]}), [])

    def test_incomplet(self):
        for facture in (None, {}, {"lignes": []}, {"lignes": [{}]}):
            self.assertTrue(anomalies(facture))

    def test_factures_signalees(self):
        self.assertEqual(set(verifier_lignes()), {
            "images/facture_00281.jpg", "images/facture_00142.jpg"})
