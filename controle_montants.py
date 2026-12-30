"""Vérifie les montants HT des lignes sans consulter les annotations."""
import json
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path


def anomalies(facture):
    if not isinstance(facture, dict) or not isinstance(facture.get("lignes"), list) or not facture["lignes"]:
        return ["lignes absentes ou illisibles"]
    erreurs = []
    for i, ligne in enumerate(facture["lignes"], 1):
        try:
            q, prix, ht = (Decimal(str(ligne[k])) for k in
                           ("quantite", "prix_unitaire_ht", "montant_ht"))
            if not all(n.is_finite() for n in (q, prix, ht)):
                raise ValueError
            calcul = (q * prix).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
            if calcul != ht:
                erreurs.append(f"ligne {i}, HT calculé {calcul}, HT extrait {ht}")
        except (TypeError, KeyError, InvalidOperation, ValueError):
            erreurs.append(f"ligne {i}, valeur absente ou illisible")
    return erreurs


def verifier_lignes():
    fichier = Path(__file__).parent / "resultats" / "predictions_apres.json"
    lignes = json.loads(fichier.read_text(encoding="utf8"), parse_float=Decimal)
    alertes = {}
    for r in lignes:
        erreurs = anomalies(r["prediction"])
        if erreurs:
            alertes[r["image"]] = erreurs
    return alertes


if __name__ == "__main__":
    for image, erreurs in verifier_lignes().items():
        print(image, " | ".join(erreurs))
