# Exemples de prédictions sur des factures de test (jamais vues à l'entraînement)

### Exemple 1 — `images/facture_00093.jpg`

![Aperçu de la facture 1](data/exemples/facture_00093.png)

- Avant fine-tuning : 2 écart(s)
- Après fine-tuning : 0 écart(s)

JSON attendu :
```json
{
 "numero": "FAC-2025-00093",
 "date": "2025-08-06",
 "date_echeance": "2025-10-05",
 "mode_paiement": "Espèces",
 "devise": "MAD",
 "fournisseur": {
  "nom": "Tazira Distribution SARL",
  "adresse": "206, avenue des Cèdres",
  "ville": "Marrakech"
 },
 "client": {
  "nom": "Kenzia Digital SARL",
  "adresse": "127, rue des Jardins",
  "ville": "Oujda"
 },
 "lignes": [
  {
   "designation": "Souris optique",
   "quantite": 1,
   "prix_unitaire_ht": 93.1,
   "montant_ht": 93.1
  },
  {
   "designation": "Disque SSD 1 To",
   "quantite": 6,
   "prix_unitaire_ht": 739.2,
   "montant_ht": 4435.2
  },
  {
   "designation": "Adaptateur USB-C",
   "quantite": 8,
   "prix_unitaire_ht": 186.45,
   "montant_ht": 1491.6
  },
  {
   "designation": "Écran 24 pouces",
   "quantite": 8,
   "prix_unitaire_ht": 1407.6,
   "montant_ht": 11260.8
  },
  {
   "designation": "Cartouche de toner",
   "quantite": 3,
   "prix_unitaire_ht": 500.25,
   "montant_ht": 1500.75
  }
 ],
 "total_ht": 18781.45,
 "taux_tva": 20,
 "montant_tva": 3756.29,
 "total_ttc": 22537.74
}
```

JSON prédit après fine-tuning :
```json
{
 "numero": "FAC-2025-00093",
 "date": "2025-08-06",
 "date_echeance": "2025-10-05",
 "mode_paiement": "Espèces",
 "devise": "MAD",
 "fournisseur": {
  "nom": "Tazira Distribution SARL",
  "adresse": "206, avenue des Cèdres",
  "ville": "Marrakech"
 },
 "client": {
  "nom": "Kenzia Digital SARL",
  "adresse": "127, rue des Jardins",
  "ville": "Oujda"
 },
 "lignes": [
  {
   "designation": "Souris optique",
   "quantite": 1,
   "prix_unitaire_ht": 93.1,
   "montant_ht": 93.1
  },
  {
   "designation": "Disque SSD 1 To",
   "quantite": 6,
   "prix_unitaire_ht": 739.2,
   "montant_ht": 4435.2
  },
  {
   "designation": "Adaptateur USB-C",
   "quantite": 8,
   "prix_unitaire_ht": 186.45,
   "montant_ht": 1491.6
  },
  {
   "designation": "Écran 24 pouces",
   "quantite": 8,
   "prix_unitaire_ht": 1407.6,
   "montant_ht": 11260.8
  },
  {
   "designation": "Cartouche de toner",
   "quantite": 3,
   "prix_unitaire_ht": 500.25,
   "montant_ht": 1500.75
  }
 ],
 "total_ht": 18781.45,
 "taux_tva": 20,
 "montant_tva": 3756.29,
 "total_ttc": 22537.74
}
```

### Exemple 2 — `images/facture_00109.jpg`

![Aperçu de la facture 2](data/exemples/facture_00109.png)

- Avant fine-tuning : 2 écart(s)
- Après fine-tuning : 0 écart(s)

JSON attendu :
```json
{
 "numero": "FAC-2026-00109",
 "date": "2026-09-28",
 "date_echeance": "2026-10-28",
 "mode_paiement": "Chèque",
 "devise": "MAD",
 "fournisseur": {
  "nom": "Kenzia Conseil SARL",
  "adresse": "5, rue des Oliviers",
  "ville": "Safi"
 },
 "client": {
  "nom": "Solvia Solutions SARL",
  "adresse": "75, rue des Jardins",
  "ville": "Casablanca"
 },
 "lignes": [
  {
   "designation": "Imprimante laser",
   "quantite": 6,
   "prix_unitaire_ht": 1971.2,
   "montant_ht": 11827.2
  },
  {
   "designation": "Câble réseau 5 m",
   "quantite": 5,
   "prix_unitaire_ht": 39.2,
   "montant_ht": 196.0
  },
  {
   "designation": "Support pour ordinateur",
   "quantite": 10,
   "prix_unitaire_ht": 250.95,
   "montant_ht": 2509.5
  },
  {
   "designation": "Casque USB",
   "quantite": 3,
   "prix_unitaire_ht": 350.3,
   "montant_ht": 1050.9
  }
 ],
 "total_ht": 15583.6,
 "taux_tva": 20,
 "montant_tva": 3116.72,
 "total_ttc": 18700.32
}
```

JSON prédit après fine-tuning :
```json
{
 "numero": "FAC-2026-00109",
 "date": "2026-09-28",
 "date_echeance": "2026-10-28",
 "mode_paiement": "Chèque",
 "devise": "MAD",
 "fournisseur": {
  "nom": "Kenzia Conseil SARL",
  "adresse": "5, rue des Oliviers",
  "ville": "Safi"
 },
 "client": {
  "nom": "Solvia Solutions SARL",
  "adresse": "75, rue des Jardins",
  "ville": "Casablanca"
 },
 "lignes": [
  {
   "designation": "Imprimante laser",
   "quantite": 6,
   "prix_unitaire_ht": 1971.2,
   "montant_ht": 11827.2
  },
  {
   "designation": "Câble réseau 5 m",
   "quantite": 5,
   "prix_unitaire_ht": 39.2,
   "montant_ht": 196.0
  },
  {
   "designation": "Support pour ordinateur",
   "quantite": 10,
   "prix_unitaire_ht": 250.95,
   "montant_ht": 2509.5
  },
  {
   "designation": "Casque USB",
   "quantite": 3,
   "prix_unitaire_ht": 350.3,
   "montant_ht": 1050.9
  }
 ],
 "total_ht": 15583.6,
 "taux_tva": 20,
 "montant_tva": 3116.72,
 "total_ttc": 18700.32
}
```

### Exemple 3 — `images/facture_00176.jpg`

![Aperçu de la facture 3](data/exemples/facture_00176.png)

- Avant fine-tuning : 2 écart(s)
- Après fine-tuning : 0 écart(s)

JSON attendu :
```json
{
 "numero": "FAC-2026-00176",
 "date": "2026-08-31",
 "date_echeance": "2026-10-15",
 "mode_paiement": "Espèces",
 "devise": "MAD",
 "fournisseur": {
  "nom": "Zelvia Bureau SARL",
  "adresse": "276, rue des Oliviers",
  "ville": "Oujda"
 },
 "client": {
  "nom": "Kenzia Services SARL",
  "adresse": "45, boulevard des Arts",
  "ville": "Rabat"
 },
 "lignes": [
  {
   "designation": "Souris optique",
   "quantite": 6,
   "prix_unitaire_ht": 77.9,
   "montant_ht": 467.4
  },
  {
   "designation": "Clé USB 64 Go",
   "quantite": 12,
   "prix_unitaire_ht": 116.55,
   "montant_ht": 1398.6
  },
  {
   "designation": "Adaptateur USB-C",
   "quantite": 10,
   "prix_unitaire_ht": 135.3,
   "montant_ht": 1353.0
  },
  {
   "designation": "Ramette de papier A4",
   "quantite": 6,
   "prix_unitaire_ht": 57.78,
   "montant_ht": 346.68
  }
 ],
 "total_ht": 3565.68,
 "taux_tva": 20,
 "montant_tva": 713.14,
 "total_ttc": 4278.82
}
```

JSON prédit après fine-tuning :
```json
{
 "numero": "FAC-2026-00176",
 "date": "2026-08-31",
 "date_echeance": "2026-10-15",
 "mode_paiement": "Espèces",
 "devise": "MAD",
 "fournisseur": {
  "nom": "Zelvia Bureau SARL",
  "adresse": "276, rue des Oliviers",
  "ville": "Oujda"
 },
 "client": {
  "nom": "Kenzia Services SARL",
  "adresse": "45, boulevard des Arts",
  "ville": "Rabat"
 },
 "lignes": [
  {
   "designation": "Souris optique",
   "quantite": 6,
   "prix_unitaire_ht": 77.9,
   "montant_ht": 467.4
  },
  {
   "designation": "Clé USB 64 Go",
   "quantite": 12,
   "prix_unitaire_ht": 116.55,
   "montant_ht": 1398.6
  },
  {
   "designation": "Adaptateur USB-C",
   "quantite": 10,
   "prix_unitaire_ht": 135.3,
   "montant_ht": 1353.0
  },
  {
   "designation": "Ramette de papier A4",
   "quantite": 6,
   "prix_unitaire_ht": 57.78,
   "montant_ht": 346.68
  }
 ],
 "total_ht": 3565.68,
 "taux_tva": 20,
 "montant_tva": 713.14,
 "total_ttc": 4278.82
}
```

## Factures encore fausses après fine-tuning : 2 sur 30

### `images/facture_00281.jpg`
- `lignes[0].prix_unitaire_ht` : attendu `1138.5` → prédit `138.5`

### `images/facture_00142.jpg`
- `client.adresse` : attendu `39, avenue des Cèdres` → prédit `39, avenue des Cédres`
- `lignes[3].prix_unitaire_ht` : attendu `469.8` → prédit `489.8`
