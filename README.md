# Fine-tuning LoRA de Qwen2.5-VL-3B pour l'extraction de factures

Activité pratique n°7 — Fine-tuning d'un modèle vision-langage (VLM) pour lire l'image d'une facture
et produire un JSON structuré (numéro, dates, fournisseur, client, lignes, totaux).

[Compte rendu](COMPTE_RENDU.md) · [Notebook](colab_vlm_factures.ipynb) · [Exemples](EXEMPLES_PREDICTIONS.md)

Les sorties d’entraînement proviennent de la session Colab initiale. Le tableau et les graphiques de scores ont été recalculés à partir des réponses brutes enregistrées. Les 30 images de test sont distinctes des images d’entraînement et de validation par leur chemin. Il s’agit de factures synthétiques réservées au test.

## Résultats (30 factures de test)

| Métrique | Avant (%) | Après (%) | Gain (points) |
|---|---:|---:|---:|
| JSON brut strict | 0 | 100 | +100 |
| JSON après nettoyage | 100 | 100 | 0 |
| Champs exacts | 98,47 | 99,75 | +1,29 |
| **Facture exacte** | **63,33** | **93,33** | **+30** |
| Numéro exact | 100 | 100 | 0 |
| TTC exact | 100 | 100 | 0 |
| **Lignes exactes** | **73,33** | **93,33** | **+20** |

Avant adaptation, les 30 réponses sont entourées de balises Markdown. Après adaptation, les 30 objets sont directement lisibles. Le nettoyage permet de récupérer les 30 objets dans les deux cas. Cette distinction sépare le respect du format des erreurs de lecture. Les gains sont calculés avant arrondi.

Le fine-tuning apporte son gain sur les lignes du tableau : 28 factures sur 30 sont entièrement correctes (19 avant).
Les 2 erreurs restantes sont des erreurs de lecture d'un caractère (un chiffre manquant, un 6 lu 8, un accent) :
voir [`EXEMPLES_PREDICTIONS.md`](EXEMPLES_PREDICTIONS.md) et [`COMPTE_RENDU.md`](COMPTE_RENDU.md).

![Comparaison avant/après](resultats/comparaison.png)
![Courbes de loss](resultats/loss.png)

## Données (`data/`)

| Fichier | Exemples |
|---|---|
| `train.jsonl` | 242 |
| `validation.jsonl` | 30 |
| `test.jsonl` | 30 |

Les 300 images (`images/facture_XXXXX.jpg`) ne sont pas versionnées ; 3 exemples sont dans `data/exemples/`.
Chaque ligne d'un `.jsonl` contient une image et le JSON attendu :

```json
{"image": "images/facture_00240.jpg",
 "label": {"numero": "FAC-2025-00240", "date": "2025-03-28", "date_echeance": "2025-05-12",
           "mode_paiement": "Virement", "devise": "MAD",
           "fournisseur": {"nom": "...", "adresse": "...", "ville": "..."},
           "client": {"nom": "...", "adresse": "...", "ville": "..."},
           "lignes": [{"designation": "...", "quantite": 2, "prix_unitaire_ht": 282.1, "montant_ht": 564.2}],
           "total_ht": 12445.4, "taux_tva": 20, "montant_tva": 2489.08, "total_ttc": 14934.48}}
```

## Méthode

- Modèle : `Qwen/Qwen2.5-VL-3B-Instruct`, entraîné sur Google Colab (GPU T4, float16).
- LoRA : r = 8, alpha = 16, dropout = 0,05, sur `q_proj` et `v_proj`.
- `SFTTrainer` : 2 époques, learning rate 1e-4, batch 1 avec accumulation de gradient 4, `completion_only_loss=True`, `gradient_checkpointing`.
- Évaluation : mêmes 30 factures et même prompt avant/après, avec normalisation des dates et des nombres ;
  une réponse inexploitable après nettoyage compte zéro.

## Contenu du dépôt

| Fichier / dossier | Rôle |
|---|---|
| `colab_vlm_factures.ipynb` | notebook complet : baseline, entraînement, courbes, évaluation avant/après |
| `data/` | jeux d'entraînement, de validation et de test, 3 images originales et 3 aperçus de test extraits du notebook |
| `resultats/` | courbes (`loss.png`, `historique.png`), tableau (`comparaison.*`), scores, prédictions |
| `COMPTE_RENDU.md` | résultats, interprétation, difficultés, améliorations |
| `EXEMPLES_PREDICTIONS.md` | exemples de prédictions et analyse des erreurs restantes |
| `exemples_predictions.py` | script qui génère `EXEMPLES_PREDICTIONS.md` à partir des prédictions |

L'adaptateur LoRA (quelques dizaines de Mo) n'est pas versionné.

## Vérifier les résultats sans GPU

Après décompression, ouvrir un terminal dans le dossier du projet et lancer `python verifier_resultats.py` avec Python 3.10 ou plus récent. Le script utilise uniquement la bibliothèque standard. Il contrôle les partitions, les annotations, les prédictions et les sept lignes du tableau.

Le fichier d’entraînement contient 242 lignes pour 240 chemins distincts. La facture 00184 apparaît trois fois à l’identique et reçoit donc davantage de poids. Les lignes originales sont conservées pour documenter l’expérience. Un prochain essai devrait dédupliquer avant entraînement et comparer les résultats sur le même test.

## Reproduire l’entraînement sur Colab

Les 300 images du TP sont installées localement dans `data/images/` et exclues de Git. Les 242 exemples d’entraînement correspondent à 240 images distinctes. La facture 00184 apparaît trois fois dans le fichier fourni. Les 30 images de validation et les 30 de test sont distinctes de celles de l’entraînement.

Pour installer les images après clonage sous Windows, exécuter depuis la racine du dépôt dans PowerShell avec Python 3.10 ou plus récent puis vérifier les partitions.

```powershell
python -m pip install Pillow
python preparer_dataset.py "$HOME\Downloads\factures.zip"
python preparer_dataset.py
```

 Les images et aperçus de démonstration ne suffisent pas pour réentraîner le modèle. La section 8 du notebook génère l’adaptateur nécessaire à la section 12.

1. Placer `factures.zip` à la racine de Mon Drive ou sélectionner le ZIP du cours au moment où Colab le demande.
2. Ouvrir `colab_vlm_factures.ipynb` dans Google Colab avec un GPU T4.
3. Mettre `RAPIDE = True` pour un essai rapide, puis `RAPIDE = False` pour l'entraînement complet (plusieurs heures).

## Origine des résultats

Rendu par Aicha El Hamaoui. Le notebook et les prédictions proviennent du projet FineTuning-VLM-Factures, révision d0c314a. Les scores ont été recalculés à partir des sorties enregistrées.

## Contrôles locaux avant livraison

Depuis le dossier du projet avec Python 3.10 ou ultérieur, lancer les commandes suivantes.

```powershell
python -m unittest -v
python controle_montants.py
```

La première commande exécute les tests sans GPU. La seconde vérifie les prédictions après entraînement sans consulter les réponses attendues. Elle multiplie la quantité par le prix unitaire, arrondit au centime et compare le résultat au montant HT extrait.

Sur 30 factures, le contrôle signale la ligne 1 de la facture 00281 et la ligne 4 de la facture 00142. Une alerte demande de relire la facture. Elle ne permet pas à elle seule de déterminer quel chiffre corriger. Une erreur dans une adresse peut aussi passer inaperçue.

## Test LoRA sur Tesla T4

Le [notebook exécuté dans Colab](Test_LoRA_Factures.ipynb) vérifie une mise à jour de Qwen2.5-VL-3B avec LoRA. Deux factures du lot de validation initial sont intégrées au notebook. La première sert à entraîner le modèle pendant un pas et la seconde à mesurer la perte de contrôle.

La perte de contrôle passe de 0,11346 à 0,11083 (−2,32 %). La variation maximale des poids LoRA atteint environ 0,0001. Ce test confirme la mise à jour des poids. Une seule facture de contrôle ne permet pas de conclure à une amélioration générale ni de reproduire les scores sur 30 factures.

Pour reproduire ce test, ouvrir le notebook dans Colab, sélectionner un GPU T4 et exécuter toutes les cellules. L’adaptateur de test est enregistré dans le dossier temporaire `/content/adaptateur_test` de la session Colab.
