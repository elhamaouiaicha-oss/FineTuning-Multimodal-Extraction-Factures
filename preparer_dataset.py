"""Installe les images du TP sans remplacer les annotations ni les fichiers existants."""
import argparse
import json
import re
from pathlib import Path
from zipfile import ZipFile
from PIL import Image

DATA = Path(__file__).resolve().parent / "data"


def preparer(archive=None):
    jeux = {}
    for nom in ("train", "validation", "test"):
        fichier = DATA / (nom + ".jsonl")
        lignes = [json.loads(l) for l in fichier.read_bytes().splitlines() if l.strip()]
        if archive:
            contenu = archive.read("factures/" + fichier.name)
            if lignes != [json.loads(l) for l in contenu.splitlines() if l.strip()]:
                raise ValueError(f"Annotations différentes dans {fichier.name}")
        noms = {r["image"] for r in lignes}
        if not noms or any(not re.fullmatch(r"images/facture_[0-9]+[.]jpg", n) for n in noms):
            raise ValueError(f"Chemin invalide ou partition vide dans {nom}")
        if any(noms & autres for autres in jeux.values()):
            raise ValueError(f"Chevauchement de partitions dans {nom}")
        jeux[nom] = noms
        print(f"{nom} : {len(lignes)} lignes, {len(noms)} images distinctes")
    images = set.union(*jeux.values())
    if archive:
        (DATA / "images").mkdir(exist_ok=True)
    for nom in sorted(images):
        cible = DATA / nom
        if not cible.resolve().is_relative_to(DATA.resolve()):
            raise ValueError(nom)
        if archive:
            contenu = archive.read("factures/" + nom)
            if cible.exists():
                if cible.read_bytes() != contenu:
                    raise ValueError(f"Image locale différente : {nom}")
            else:
                with cible.open("xb") as flux:
                    flux.write(contenu)
        if not cible.is_file():
            raise FileNotFoundError(f"{nom} absent. Relancer avec le chemin de factures.zip")
        with Image.open(cible) as im:
            im.load()
            if im.format != "JPEG":
                raise ValueError(nom)
    print(f"{len(images)} images vérifiées, aucune image manquante.")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("zip", nargs="?", help="Chemin vers factures.zip du cours")
    args = cli.parse_args()
    if args.zip:
        with ZipFile(args.zip) as archive:
            preparer(archive)
    else:
        preparer()

