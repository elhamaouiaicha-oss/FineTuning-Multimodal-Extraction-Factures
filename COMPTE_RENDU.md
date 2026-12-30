# Compte rendu — Activité pratique n°7
## Fine-tuning d'un modèle vision-langage (Qwen2.5-VL-3B) pour l'extraction de factures

Rendu par Aicha El Hamaoui

## 1. Objectif

Apprendre à un modèle multimodal à lire l'**image d'une facture** et à renvoyer un **JSON structuré** :
numéro, dates, mode de paiement, devise, fournisseur, client, lignes (désignation, quantité, prix unitaire HT, montant HT),
total HT, taux de TVA, montant de TVA, total TTC.

## 2. Méthode

| Élément | Choix |
|---|---|
| Modèle de base | `Qwen/Qwen2.5-VL-3B-Instruct` |
| Technique | LoRA (Low-Rank Adaptation) sur `q_proj` et `v_proj` |
| Hyperparamètres LoRA | rang r = 8, alpha = 16, dropout = 0,05 |
| Entraînement | `SFTTrainer`, 2 époques, learning rate 1e-4, batch 1 × accumulation de gradient 4 (batch effectif 4) |
| Perte | `completion_only_loss=True` : la loss ne porte que sur le JSON de la réponse |
| Données | 242 factures d'entraînement, 30 de validation, 30 de test (images + JSON attendu) |
| Matériel | Google Colab, GPU T4 (float16, `gradient_checkpointing`) |
| Résolution d'image | limitée à 768 × 28 × 28 pixels pour tenir en mémoire |

Le modèle de base n'est pas modifié : seules les petites matrices LoRA sont entraînées, puis sauvegardées dans un adaptateur.

**Évaluation.** Les mêmes 30 factures de test sont évaluées avant et après le fine-tuning, avec le même prompt.
Les dates et les nombres sont normalisés avant comparaison. Les métriques :
JSON brut strict, JSON après nettoyage, % de champs exacts, facture entièrement exacte, numéro exact, total TTC exact, lignes exactes.
Un objet impossible à récupérer compte zéro pour les métriques métier.

Le fichier d’entraînement contient 242 lignes pour 240 chemins distincts. La facture 00184 apparaît trois fois à l’identique et reçoit donc davantage de poids. Les lignes originales sont conservées pour documenter l’expérience. Un prochain essai devrait dédupliquer avant entraînement et comparer les résultats sur le même test.

### Choix des hyperparamètres

| Réglage | Rôle dans cette expérience |
|---|---|
| Rang 8 et alpha 16 | Le rang limite la taille des matrices A et B. Avec la convention LoRA utilisée, le facteur alpha/r vaut 2 et règle l’amplitude de la correction. |
| Dropout 0,05 | Pendant l’entraînement, 5 % des activations en entrée de la branche LoRA sont écartées aléatoirement pour limiter le surapprentissage. |
| q_proj et v_proj | Adapter les projections des requêtes et des valeurs modifie la façon dont l’attention sélectionne et transmet l’information. |
| Batch 1, accumulation 4 | Une image à la fois limite le pic mémoire. Quatre micro-lots contribuent en général à chaque mise à jour. |
| Taux cible 0,0001 | Une montée progressive sur environ 5 % des étapes limite les mises à jour brusques au début. La décroissance affine ensuite les poids. |
| Deux époques | Deux passages sur les données avec validation à la fin de chaque passage. La plus faible perte de validation détermine le modèle conservé. |
| Perte sur la réponse | Le modèle apprend à produire les valeurs et la structure attendues sans devoir reproduire la consigne. |
| Gradient checkpointing | Le recalcul de certaines activations pendant la rétropropagation réduit la mémoire nécessaire au prix de calculs supplémentaires. |

## 3. Résultats

Les sorties d’entraînement proviennent de la session Colab initiale. Le tableau et les graphiques de scores ont été recalculés à partir des réponses brutes enregistrées. Les 30 images de test sont distinctes des images d’entraînement et de validation par leur chemin. Il s’agit de factures synthétiques réservées au test.

| Métrique | Avant (%) | Après (%) | Gain (points) |
|---|---:|---:|---:|
| JSON brut strict | 0 | 100 | +100 |
| JSON après nettoyage | 100 | 100 | 0 |
| Champs exacts | 98,47 | 99,75 | +1,29 |
| **Facture exacte** | **63,33** | **93,33** | **+30** |
| Numéro exact | 100 | 100 | 0 |
| TTC exact | 100 | 100 | 0 |
| **Lignes exactes** | **73,33** | **93,33** | **+20** |

Sur 30 factures, le nombre de factures entièrement correctes passe de **19 à 28**, et celui des factures avec toutes les lignes correctes de **22 à 28**.

Graphiques : `resultats/comparaison.png` (avant/après), `resultats/loss.png` et `resultats/historique.png` (courbes d'apprentissage).

Avant adaptation, les 30 réponses sont entourées de balises Markdown. Après adaptation, les 30 objets sont directement lisibles. Le nettoyage permet de récupérer les 30 objets dans les deux cas. Cette distinction sépare le respect du format des erreurs de lecture. Les gains sont calculés avant arrondi.

### Lecture des courbes

La perte d’entraînement passe de 0,05758 au pas 5 à 0,00164 au pas 120. La perte de validation descend de 0,004576 au pas 61 à 0,002416 au pas 122, soit une baisse de 47,2 %. **checkpoint-122** est donc le meilleur des deux points évalués. Rien n’indique une remontée de la perte de validation, mais deux mesures ne suffisent pas pour exclure un surapprentissage ultérieur.

Le taux d’apprentissage monte de 5,71 × 10⁻⁵ au pas 5 à 9,83 × 10⁻⁵ au pas 10, puis descend à 2,61 × 10⁻⁶ au pas 120. Ce profil correspond à la montée progressive suivie de la décroissance prévue.

La norme du gradient mesure l’amplitude globale des dérivées avant la mise à jour. Elle passe de 0,0881 au pas 5 à 0,0124 au pas 120, avec des fluctuations. La baisse simultanée des pertes et l’absence de hausse durable de la norme suggèrent un apprentissage stable. La norme seule ne prouve pas la convergence.

![Historique](resultats/historique.png)

## 4. Interprétation

- Le modèle de base est déjà très bon sur les champs simples : le JSON après nettoyage est valide dans 100 % des cas, et le numéro et le total TTC sont toujours justes.
  Le gain de ces métriques est donc nul, car elles sont déjà au maximum.
- Le fine-tuning apporte son gain là où le modèle de base se trompait : **les lignes du tableau** (+20 points) et donc la **facture entièrement exacte** (+30 points).
  L'adaptation apprend le format exact attendu (ordre des champs, nombres, dates AAAA-MM-JJ, nombre de lignes) et à lire fidèlement le tableau.
- Le gain sur les « champs exacts » semble petit (+1,29 point) parce que cette métrique compte chaque feuille du JSON, et la grande majorité était déjà juste.
  Une seule erreur sur une ligne suffit en revanche à rendre la facture entière fausse, d'où le fort écart sur « facture exacte ».
- **Analyse des 2 factures encore fausses** (détail dans `EXEMPLES_PREDICTIONS.md`) : ce sont des erreurs de lecture d'un seul caractère, jamais de structure.
  - Facture 00281 : prix unitaire d'une ligne lu `138.5` au lieu de `1138.5` (un chiffre manquant).
  - Facture 00142 : prix unitaire lu `489.8` au lieu de `469.8` (6 confondu avec 8), et adresse du client `39, avenue des Cédres` au lieu de `Cèdres` (accent confondu).
  - Dans les deux cas, le prix unitaire est faux alors que le montant HT de la ligne est juste : une vérification `quantité × prix unitaire = montant HT` détecterait ces erreurs automatiquement.
- Le coût est faible : seules les matrices LoRA sont entraînées (quelques dizaines de Mo d'adaptateur, contre 3 milliards de paramètres gelés).

## 5. Difficultés rencontrées

- **Mémoire GPU** : le T4 (environ 15 Go) est limité. Il a fallu réduire la résolution des images, activer le `gradient_checkpointing` et utiliser un batch de 1 avec accumulation de gradient.
  Recharger un deuxième modèle dans la même session faisait déborder la mémoire (`CUDA out of memory`) : il faut libérer explicitement la mémoire ou redémarrer la session.
- **Durée** : l'inférence sur 30 factures prend plusieurs dizaines de minutes, parce que chaque facture génère un long JSON. La durée enregistrée par le trainer est de 38 min 12 s, hors évaluations génératives.
- **Session Colab** : une actualisation de la page a interrompu une cellule. Les résultats étaient sauvegardés sur Google Drive, ce qui a évité de tout relancer ; un notebook de reprise a aussi été préparé.
- **Évaluation** : le notebook d'origine ignorait les sorties qui n'étaient pas un JSON valide, ce qui aurait gonflé les scores. Ces sorties comptent maintenant pour 0.
- **Environnement** : conflits de versions de paquets sur Colab (`pandas`, `pyarrow`), sans conséquence sur le notebook.

## 6. Limites

- Seulement **30 factures de test** : chaque facture pèse environ 3,3 points. L'écart est net, mais un petit écart serait peu fiable.
- Les factures sont **synthétiques et propres**, avec une mise en page régulière. Les résultats ne se généralisent pas automatiquement à des scans réels (flous, penchés, mises en page variées).
- Les 2 factures encore fausses ont été analysées (voir section 4) : ce sont des erreurs de lecture isolées d'un caractère, pas des erreurs de structure.

## 7. Améliorations possibles

- Corriger les erreurs de lecture de chiffres en augmentant la résolution des images (les erreurs restantes sont des chiffres ou accents mal lus), éventuellement avec QLoRA pour gagner la mémoire nécessaire.
- Ajouter plus de données et de la variété : scans réels, images floues ou inclinées, autres mises en page, autres devises.
- Augmenter le rang LoRA ou cibler plus de modules (`all-linear`), et entraîner plus d'époques en surveillant la validation loss.
- Essayer **QLoRA** (modèle quantifié en 4 bits) pour libérer de la mémoire et augmenter la résolution des images.
- Ajouter une **vérification métier** après l'extraction : quantité × prix unitaire = montant HT pour chaque ligne, somme des lignes = total HT, total HT × (1 + TVA) = total TTC. Elle repérerait les 2 erreurs restantes.
- Évaluer sur de vraies factures et intégrer le modèle dans le projet MaintiDoc / SAV (facture, date d'achat, numéro de série, garantie).

## 8. Notions à retenir

| Notion | Idée |
|---|---|
| Fine-tuning complet | tous les poids du modèle sont réentraînés : très coûteux en mémoire |
| LoRA | on gèle le modèle et on entraîne de petites matrices de faible rang ajoutées aux couches ciblées (ici `q_proj`, `v_proj`) |
| QLoRA | LoRA appliqué sur un modèle quantifié en 4 bits (NF4) : encore moins de mémoire |
| Quantification | réduire la précision des poids (16 bits vers 8 ou 4 bits) pour gagner de la mémoire, sans réentraîner |
| Distillation | entraîner un petit modèle « élève » à imiter un grand modèle « enseignant » |
| SFT | fine-tuning supervisé : exemples entrée/sortie attendue |


## 9. Méthodes d’apprentissage et distillation

Le pré-entraînement continu expose le modèle à des documents métier pour enrichir sa connaissance du domaine. Le SFT lui montre des couples entrée-réponse, ici une image accompagnée d’une consigne et le JSON attendu. Le SFT définit la tâche d’apprentissage et LoRA détermine quels paramètres sont modifiés. On peut donc les combiner.

Pour apprendre des préférences, on pourrait demander à des évaluateurs de choisir entre deux extractions. Le RLHF classique apprend une récompense à partir des choix humains. PPO est un algorithme qui peut optimiser cette récompense en limitant les changements brusques de comportement. DPO exploite directement les paires de réponses préférées et rejetées sans entraîner de modèle de récompense séparé. Dans ce TP, les annotations exactes permettent un apprentissage supervisé.

### Trois formes de distillation

Un professeur de 72 milliards de paramètres pourrait guider un élève de 3 milliards. Trois approches sont envisageables.

1. **Réponses.** Le professeur produit des JSON sur des factures non annotées. Après contrôle des montants et correction des erreurs, ces exemples servent au SFT de l’élève.
2. **Probabilités.** L’élève apprend à rapprocher sa distribution de celle du professeur à chaque jeton. Cela transmet aussi l’incertitude entre deux chiffres visuellement proches et nécessite des distributions comparables.
3. **Représentations.** L’élève apprend à reproduire certaines activations internes du professeur. Une projection peut aligner des dimensions différentes, par exemple pour représenter les lignes du tableau.

Ces approches restent des perspectives. L’expérience réalisée utilise le SFT avec LoRA, sans professeur ni quantification 4 bits.

## 10. Intégration envisagée dans MaintiDoc

Un agent reçoit la facture, appelle le modèle puis vérifie le schéma JSON, les types et les calculs. Par exemple, un écart entre quantité × prix unitaire et montant HT déclenche une revue humaine avant enregistrement. Le système conserve l’image source pour permettre la vérification.

Pour le SAV, un module de RAG multimodal pourrait rechercher les clauses de garantie et les pages de manuel correspondant à la référence du produit. Une photo de panne ou une capture d’écran enrichirait la recherche. L’agent présenterait les justificatifs et signalerait toute référence ambiguë avant de proposer un diagnostic.