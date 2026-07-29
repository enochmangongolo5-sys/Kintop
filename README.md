# 📊 KinTopFashion — Analyse des ventes & recommandations stratégiques

Analyse data-to-decision des ventes de **KinTopFashion**, une enseigne de prêt-à-porter opérant
5 boutiques à Kinshasa (RDC), sur la période **juin 2024 – décembre 2025**.

Ce projet reproduit et prolonge en **Python** une première analyse réalisée sous Excel : nettoyage
des données, construction de KPI, dashboard visuel, analyses approfondies, résumé exécutif et
recommandations stratégiques orientées action.

## 🎯 Objectif du projet

Transformer 500 lignes de transactions brutes en :
- des **KPI** fiables (chiffre d'affaires, panier moyen, taux de complétion, taux de retour, etc.) ;
- un **dashboard visuel** synthétique ;
- des **analyses approfondies** (boutiques, catégories, canaux, clientèle, équipe de vente, saisonnalité) ;
- un **résumé exécutif** d'une page ;
- **5 recommandations stratégiques** concrètes et mesurables ;
- une **conclusion business** avec plan d'action à 90 jours.

## 🗂️ Structure du projet

```
kintop_project/
├── data/
│   └── KinTopFashion.xlsx          # Données sources (feuille "data", 500 commandes, 31 colonnes)
├── notebooks/
│   └── KinTopFashion_Analysis.ipynb # Notebook principal (exécuté, avec sorties et graphiques)
├── outputs/
│   ├── kpi_summary.csv             # Tableau des KPI globaux
│   ├── KinTopFashion_clean.csv     # Jeu de données nettoyé (réutilisable pour BI/reporting)
│   └── figures/                    # Graphiques exportés en PNG (dashboard + analyses détaillées)
├── requirements.txt                # Dépendances Python
├── README.md                       # Ce fichier
└── LICENSE                         # Licence du projet (MIT)
```

## 🔍 Données

Le fichier source contient une feuille unique `data`, au format transactionnel (une ligne = une
commande), avec 31 variables : identifiants (commande, client, produit), informations produit
(catégorie, taille, couleur, prix), informations de vente (canal, boutique, vendeur, mode de
paiement, remise), statut de la commande, indicateurs client (fidélité, code promo) et variables
temporelles (date, année, mois, jour de semaine).

**Points de vigilance identifiés lors de l'audit qualité (détaillés dans le notebook, section 3) :**
- Les colonnes monétaires (`UnitPrice`, `DiscountPct`, `DiscountAmount`, `TotalPrice`) utilisent la
  virgule comme séparateur décimal et sont importées en texte → converties en `float`.
- La colonne `Notes` est vide à 100 % → supprimée.
- La colonne `Segment` (Homme/Femme/Enfant) ne correspond pas de façon fiable au `Gender` ou à l'`Age`
  du client : elle doit être interprétée comme un **rayon produit**, pas comme un profil démographique.
- La colonne `City` est constante (une seule ville) → l'analyse géographique se fait via `Store`.

## 🚀 Reproduire l'analyse

### Prérequis
- Python 3.10+
- Jupyter (Notebook ou JupyterLab)

### Installation

```bash
python -m venv venv
source venv/bin/activate        # Windows : venv\Scripts\activate
pip install -r requirements.txt
```

### Exécution

```bash
jupyter notebook notebooks/KinTopFashion_Analysis.ipynb
```

Puis exécuter les cellules dans l'ordre (`Kernel > Restart & Run All`). Les graphiques sont
automatiquement enregistrés dans `outputs/figures/`, et les tableaux de synthèse (KPI, données
nettoyées) dans `outputs/`.

## 📈 Aperçu des résultats clés

| Indicateur | Valeur |
|---|---|
| Chiffre d'affaires encaissé (commandes complétées) | ≈ 69 944 $ |
| Panier moyen (AOV) | ≈ 165 $ |
| Taux de complétion des commandes | 84,6 % |
| Revenu "à risque" (attente/annulé/retourné) | ≈ 11 158 $ (≈ 14 % du CA potentiel) |
| Meilleure boutique / moins bonne | Gombe Flagship / Limete Boutique (écart x4,5) |
| Catégories les plus performantes | Coat, Jacket (≈ 34 % du CA à elles deux) |

Le détail complet (méthodologie, graphiques, résumé exécutif, 5 recommandations stratégiques et
plan d'action) se trouve dans le notebook `notebooks/KinTopFashion_Analysis.ipynb`.

## 🧰 Stack technique

- `pandas` / `numpy` — manipulation et agrégation des données
- `matplotlib` / `seaborn` — visualisation et dashboard
- `openpyxl` — lecture du fichier Excel source
- `jupyter` — environnement d'analyse

## 📄 Licence

Ce projet est distribué sous licence **MIT** — voir le fichier [LICENSE](./LICENSE).
Les données utilisées sont un jeu de données d'exemple à usage d'analyse ; aucune donnée personnelle
réelle n'est exposée dans ce dépôt.
