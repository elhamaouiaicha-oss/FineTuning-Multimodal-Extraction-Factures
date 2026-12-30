"""Génère EXEMPLES_PREDICTIONS.md à partir de resultats/predictions_avant.json et predictions_apres.json.
Usage (depuis la racine du dépôt) : python exemples_predictions.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
R = ROOT / "resultats"
avant = json.loads((R / "predictions_avant.json").read_text(encoding="utf-8"))
apres = json.loads((R / "predictions_apres.json").read_text(encoding="utf-8"))


def feuilles(x, chemin=""):
    if isinstance(x, dict) and x:
        out = {}
        for k, v in x.items():
            out.update(feuilles(v, f"{chemin}.{k}" if chemin else k))
        return out
    if isinstance(x, list) and x:
        out = {}
        for i, v in enumerate(x):
            out.update(feuilles(v, f"{chemin}[{i}]"))
        return out
    return {chemin: x}


def ecarts(cible, pred):
    if not isinstance(pred, dict):
        return ["sortie non exploitable (JSON invalide)"]
    a, b = feuilles(cible), feuilles(pred)
    res = []
    for k in sorted(a.keys() | b.keys()):
        va, vb = a.get(k, "(absent)"), b.get(k, "(absent)")
        try:
            egal = float(va) == float(vb)
        except (TypeError, ValueError):
            egal = va == vb
        if not egal:
            res.append(f"`{k}` : attendu `{va}` → prédit `{vb}`")
    return res


def bloc(titre, r_av, r_ap):
    cible = r_ap["target"]
    e_av, e_ap = ecarts(cible, r_av["prediction"]), ecarts(cible, r_ap["prediction"])
    s = [f"### {titre} — `{r_ap['image']}`", ""]
    image = Path("data/exemples") / Path(r_ap["image"]).with_suffix(".png").name
    if (ROOT / image).is_file():
        s.extend([f"![Aperçu de la facture {titre.split()[-1]}]({image.as_posix()})", ""])
    s.append(f"- Avant fine-tuning : {len(e_av)} écart(s)")
    s.append(f"- Après fine-tuning : {len(e_ap)} écart(s)")
    for e in e_ap[:8]:
        s.append(f"  - {e}")
    s += ["", "JSON attendu :", "```json", json.dumps(cible, ensure_ascii=False, indent=1), "```", "",
          "JSON prédit après fine-tuning :", "```json",
          json.dumps(r_ap["prediction"], ensure_ascii=False, indent=1), "```", ""]
    return s


index = {r["image"]: r for r in avant}
if len(index) != len(avant) or len(apres) != len(index) or set(index) != {r["image"] for r in apres}:
    raise ValueError("Images en double ou absentes des prédictions")
avant = [index[r["image"]] for r in apres]
lignes = ["# Exemples de prédictions sur des factures de test (jamais vues à l'entraînement)", ""]
for i, (a, b) in enumerate(list(zip(avant, apres))[:3], 1):
    lignes += bloc(f"Exemple {i}", a, b)

fausses = [(a, b) for a, b in zip(avant, apres) if ecarts(b["target"], b["prediction"])]
lignes += [f"## Factures encore fausses après fine-tuning : {len(fausses)} sur {len(apres)}", ""]
for a, b in fausses:
    lignes.append(f"### `{b['image']}`")
    lignes += [f"- {e}" for e in ecarts(b["target"], b["prediction"])[:10]]
    lignes.append("")

(ROOT / "EXEMPLES_PREDICTIONS.md").write_text("\n".join(lignes), encoding="utf-8")
print("EXEMPLES_PREDICTIONS.md créé :", len(fausses), "facture(s) encore fausse(s)")
