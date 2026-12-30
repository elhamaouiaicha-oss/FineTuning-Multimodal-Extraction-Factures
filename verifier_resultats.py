import json
import re
from datetime import datetime

def feuilles(x, path=()):
    if isinstance(x, (dict, list)) and x:
        items = x.items() if isinstance(x, dict) else enumerate(x)
        return {k: v for key, y in items for k, v in feuilles(y, path + (key,)).items()}
    return {path: (("nombre" if type(x) in (float, int) else type(x).__name__), x)}

def normaliser(x, cle=None):
    if isinstance(x, dict):
        return {k: normaliser(v, k) for k, v in x.items()}
    if isinstance(x, list):
        return [normaliser(v) for v in x]
    if not isinstance(x, str):
        return x
    if cle in ("date", "date_echeance"):
        try:
            return datetime.strptime(x.strip(), "%d/%m/%Y").date().isoformat()
        except ValueError:
            return x
    if cle in ("quantite", "prix_unitaire_ht", "montant_ht", "total_ht", "taux_tva", "montant_tva", "total_ttc"):
        s = x.strip()
        if cle == "taux_tva":
            s = s.removesuffix("%").strip()
        if re.fullmatch(r"[+-]?(?:[0-9]+|[0-9]{1,3}(?:[ \u00a0\u202f][0-9]{3})+)(?:[.,][0-9]+)?", s):
            return float("".join(s.split()).replace(",", "."))
    return x

CLES = ["JSON brut strict", "JSON après nettoyage", "Champs exacts", "Facture exacte", "Numéro exact", "TTC exact", "Lignes exactes"]

def compute_scores(target, prediction, brut):
    if not isinstance(prediction, dict):          # sortie illisible = 0 partout
        return {k: 0 for k in CLES}
    target, prediction = normaliser(target), normaliser(prediction)
    a, b = feuilles(target), feuilles(prediction)
    justes = {k for k in a.keys() & b.keys() if a[k] == b[k]}
    return {"JSON brut strict": int(isinstance(lire_objet(brut), dict)),
            "JSON après nettoyage": 1,
            "Champs exacts": len(justes) / len(a.keys() | b.keys()),
            "Facture exacte": int(a == b), "Numéro exact": int(("numero",) in justes),
            "TTC exact": int(("total_ttc",) in justes),
            "Lignes exactes": int("lignes" in prediction and feuilles(target["lignes"]) == feuilles(prediction["lignes"]))}

def refuser_constante(valeur):
    raise ValueError(valeur)

def lire_objet(texte):
    try:
        obj = json.loads(texte, parse_constant=refuser_constante)
        return obj if isinstance(obj, dict) else None
    except (ValueError, TypeError):
        return None

def parser(texte):
    m = re.search(r"\{.*\}", texte, re.DOTALL)
    return lire_objet(m.group(0)) if m else None

from pathlib import Path
from statistics import mean
import csv

def verifier():
    dossier = Path(__file__).resolve().parent
    jeux = {}
    for nom in ("train", "validation", "test"):
        lignes = [json.loads(l) for l in (dossier/"data"/(nom+".jsonl")).read_text(encoding="utf-8-sig").splitlines() if l.strip()]
        jeux[nom] = {r["image"]:r["label"] for r in lignes}
        print(nom, len(lignes), "lignes,", len(jeux[nom]), "images distinctes")
    a,b,t = jeux.values()
    assert not (a.keys() & b.keys() or a.keys() & t.keys() or b.keys() & t.keys())
    scores = []
    for phase in ("avant","apres"):
        rows = json.loads((dossier/"resultats"/f"predictions_{phase}.json").read_text(encoding="utf8"))
        assert len(rows)==len(t) and {r["image"] for r in rows}==t.keys()
        valeurs = []
        for r in rows:
            assert r["target"] == t[r["image"]]
            obj = parser(r["brut"])
            assert obj == r["prediction"]
            valeurs.append(compute_scores(r["target"],obj,r["brut"]))
        scores.append({k:100*mean(v[k] for v in valeurs) for k in CLES})
    with (dossier/"resultats"/"comparaison.csv").open(encoding="utf-8-sig") as f:
        tableau = list(csv.reader(f))[1:]
    assert [r[0] for r in tableau] == CLES
    for k,*ligne in tableau:
        x,y = [s[k] for s in scores]
        assert all(abs(float(v)-n)<=0.00501 for v,n in zip(ligne,[x,y,y-x]))
        print(f"{k:24} {x:7.2f} %  {y:7.2f} %  {y-x:+7.2f} pts")

if __name__ == "__main__":
    verifier()
