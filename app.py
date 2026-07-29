"""
KinTopFashion — Dashboard Streamlit
Application interactive dérivée du notebook d'analyse (notebooks/KinTopFashion_Analysis.ipynb).
Lancement local : streamlit run app.py
"""

from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import pandas as pd
import seaborn as sns
import streamlit as st

# ---------------------------------------------------------------------------
# Configuration générale
# ---------------------------------------------------------------------------
st.set_page_config(
    page_title="KinTopFashion — Dashboard",
    page_icon="📊",
    layout="wide",
)

sns.set_theme(style="whitegrid", palette="deep")
plt.rcParams["figure.dpi"] = 120
plt.rcParams["font.size"] = 10
plt.rcParams["axes.titleweight"] = "bold"
PALETTE = sns.color_palette("flare", 10)
CURRENCY = "$"

DATA_PATH = Path(__file__).parent / "KinTopFashion.xlsx"


# ---------------------------------------------------------------------------
# Chargement & nettoyage des données (mise en cache pour la performance)
# ---------------------------------------------------------------------------
@st.cache_data
def load_data(path: Path) -> pd.DataFrame:
    df = pd.read_excel(path, sheet_name="data")

    money_cols = ["UnitPrice", "DiscountPct", "DiscountAmount", "TotalPrice"]
    for c in money_cols:
        df[c] = pd.to_numeric(
            df[c].astype(str).str.replace(",", ".", regex=False), errors="coerce"
        )

    df["OrderDate"] = pd.to_datetime(df["OrderDate"])
    df["YearMonth"] = df["OrderDate"].dt.to_period("M").astype(str)
    df["IsWeekend"] = df["Weekday"].isin(["Saturday", "Sunday"])
    df["HasPromo"] = df["PromoCode"].notna()
    df["HasDiscount"] = df["DiscountPct"] > 0
    df["LoyaltyMember"] = df["LoyaltyMember"].map({"Yes": True, "No": False})
    df["Half"] = (
        df["OrderDate"].dt.year.astype(str)
        + "-H"
        + ((df["OrderDate"].dt.month > 6).astype(int) + 1).astype(str)
    )
    if "Notes" in df.columns:
        df = df.drop(columns=["Notes"])
    return df


df = load_data(DATA_PATH)

# ---------------------------------------------------------------------------
# Sidebar — filtres
# ---------------------------------------------------------------------------
st.sidebar.title("📊 KinTopFashion")
st.sidebar.caption("Filtres du dashboard")

stores = st.sidebar.multiselect(
    "Boutique", sorted(df["Store"].unique()), default=sorted(df["Store"].unique())
)
channels = st.sidebar.multiselect(
    "Canal de vente", sorted(df["Channel"].unique()), default=sorted(df["Channel"].unique())
)
date_min, date_max = df["OrderDate"].min(), df["OrderDate"].max()
date_range = st.sidebar.date_input(
    "Période", value=(date_min, date_max), min_value=date_min, max_value=date_max
)

mask = (
    df["Store"].isin(stores)
    & df["Channel"].isin(channels)
    & (df["OrderDate"] >= pd.to_datetime(date_range[0]))
    & (df["OrderDate"] <= pd.to_datetime(date_range[1]))
)
df_f = df.loc[mask].copy()
completed = df_f[df_f["OrderStatus"] == "Completed"].copy()

st.sidebar.markdown("---")
st.sidebar.caption(
    f"{len(df_f):,} commandes filtrées sur {len(df):,} au total"
)

# ---------------------------------------------------------------------------
# Navigation par onglets
# ---------------------------------------------------------------------------
st.title("KinTopFashion — Analyse des ventes & recommandations stratégiques")
st.caption("Enseigne de prêt-à-porter, Kinshasa (RDC) — Juin 2024 à Décembre 2025")

tab_kpi, tab_dash, tab_deep, tab_summary, tab_reco = st.tabs(
    [
        "🔢 KPI",
        "📈 Dashboard",
        "🔍 Analyses détaillées",
        "📄 Résumé exécutif",
        "🎯 Recommandations & conclusion",
    ]
)

# ---------------------------------------------------------------------------
# Onglet KPI
# ---------------------------------------------------------------------------
with tab_kpi:
    st.subheader("Indicateurs clés (sur la sélection filtrée)")

    if completed.empty:
        st.warning("Aucune commande complétée pour cette sélection de filtres.")
    else:
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Chiffre d'affaires (Completed)", f"{CURRENCY}{completed['TotalPrice'].sum():,.0f}")
        c2.metric("Panier moyen (AOV)", f"{CURRENCY}{completed['TotalPrice'].mean():,.2f}")
        c3.metric("Commandes complétées", f"{len(completed):,}")
        c4.metric("Unités vendues", f"{int(completed['Quantity'].sum()):,}")

        c5, c6, c7, c8 = st.columns(4)
        taux_completion = (df_f["OrderStatus"] == "Completed").mean()
        taux_retour = (df_f["ReturnFlag"] == "Returned").mean()
        ca_risque = df_f.loc[df_f["OrderStatus"] != "Completed", "TotalPrice"].sum()
        part_loyalty = completed["LoyaltyMember"].mean()
        c5.metric("Taux de complétion", f"{taux_completion:.1%}")
        c6.metric("Taux de retour", f"{taux_retour:.1%}")
        c7.metric("CA à risque", f"{CURRENCY}{ca_risque:,.0f}")
        c8.metric("Part clients fidélité", f"{part_loyalty:.1%}")

        st.markdown("---")
        st.subheader("Table des KPI")
        kpi_table = pd.DataFrame(
            {
                "Indicateur": [
                    "CA encaissé (Completed)",
                    "CA potentiel (toutes commandes)",
                    "CA à risque (Pending+Cancelled+Returned)",
                    "Panier moyen (AOV)",
                    "Unités vendues",
                    "Taux de complétion",
                    "Taux de retour",
                    "AOV clients fidélité",
                    "AOV clients non-fidélité",
                ],
                "Valeur": [
                    f"{CURRENCY}{completed['TotalPrice'].sum():,.2f}",
                    f"{CURRENCY}{df_f['TotalPrice'].sum():,.2f}",
                    f"{CURRENCY}{ca_risque:,.2f}",
                    f"{CURRENCY}{completed['TotalPrice'].mean():,.2f}",
                    f"{int(completed['Quantity'].sum()):,}",
                    f"{taux_completion:.1%}",
                    f"{taux_retour:.1%}",
                    f"{CURRENCY}{completed.loc[completed['LoyaltyMember'], 'TotalPrice'].mean():,.2f}",
                    f"{CURRENCY}{completed.loc[~completed['LoyaltyMember'], 'TotalPrice'].mean():,.2f}",
                ],
            }
        )
        st.dataframe(kpi_table, use_container_width=True, hide_index=True)

# ---------------------------------------------------------------------------
# Onglet Dashboard
# ---------------------------------------------------------------------------
with tab_dash:
    st.subheader("Dashboard de performance commerciale")

    if completed.empty:
        st.warning("Aucune commande complétée pour cette sélection de filtres.")
    else:
        fig, axes = plt.subplots(2, 3, figsize=(18, 9))

        monthly = completed.groupby("YearMonth")["TotalPrice"].sum()
        axes[0, 0].plot(monthly.index, monthly.values, marker="o", color=PALETTE[0], linewidth=2)
        axes[0, 0].set_title("Évolution mensuelle du CA")
        axes[0, 0].tick_params(axis="x", rotation=75)
        axes[0, 0].yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))

        cat_rev = completed.groupby("ProductCategory")["TotalPrice"].sum().sort_values()
        axes[0, 1].barh(cat_rev.index, cat_rev.values, color=PALETTE[1])
        axes[0, 1].set_title("CA par catégorie de produit")

        store_rev = completed.groupby("Store")["TotalPrice"].sum().sort_values(ascending=False)
        axes[0, 2].bar(store_rev.index, store_rev.values, color=PALETTE[2])
        axes[0, 2].set_title("CA par boutique")
        axes[0, 2].tick_params(axis="x", rotation=30)

        status_counts = df_f["OrderStatus"].value_counts()
        axes[1, 0].pie(
            status_counts.values,
            labels=status_counts.index,
            autopct="%1.1f%%",
            colors=sns.color_palette("flare", len(status_counts)),
            startangle=90,
            wedgeprops={"edgecolor": "white"},
        )
        axes[1, 0].set_title("Répartition des statuts de commande")

        chan_rev = completed.groupby("Channel")["TotalPrice"].sum().sort_values(ascending=False)
        axes[1, 1].bar(chan_rev.index, chan_rev.values, color=PALETTE[4])
        axes[1, 1].set_title("CA par canal de vente")

        weekday_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
        wd_rev = completed.groupby("Weekday")["TotalPrice"].sum().reindex(weekday_order).fillna(0)
        bar_colors = ["#c0392b" if d in ("Saturday", "Sunday") else PALETTE[5] for d in weekday_order]
        axes[1, 2].bar(wd_rev.index, wd_rev.values, color=bar_colors)
        axes[1, 2].set_title("CA par jour de semaine (weekend en rouge)")
        axes[1, 2].tick_params(axis="x", rotation=45)

        plt.tight_layout()
        st.pyplot(fig)

# ---------------------------------------------------------------------------
# Onglet Analyses détaillées
# ---------------------------------------------------------------------------
with tab_deep:
    st.subheader("Analyses approfondies")

    if completed.empty:
        st.warning("Aucune commande complétée pour cette sélection de filtres.")
    else:
        section = st.selectbox(
            "Choisir une analyse",
            [
                "Statuts de commande & revenu à risque",
                "Performance des boutiques",
                "Catégories & taux de retour",
                "Canaux & évolution semestrielle",
                "Fidélité & promotions",
                "Équipe de vente",
                "Saisonnalité",
            ],
        )

        if section == "Statuts de commande & revenu à risque":
            status_rev = (
                df_f.groupby("OrderStatus")["TotalPrice"]
                .agg(CA="sum", Commandes="count")
                .sort_values("CA", ascending=False)
            )
            status_rev["Part du CA potentiel"] = status_rev["CA"] / df_f["TotalPrice"].sum()
            st.dataframe(status_rev.style.format({"CA": "{:,.0f}", "Part du CA potentiel": "{:.1%}"}))

            non_completed = status_rev.drop("Completed", errors="ignore")
            if not non_completed.empty:
                fig, ax = plt.subplots(figsize=(7, 4))
                ax.bar(non_completed.index, non_completed["CA"], color=["#e67e22", "#c0392b", "#7f8c8d"])
                ax.set_title("Revenu 'à risque' par statut (hors Completed)")
                for i, v in enumerate(non_completed["CA"]):
                    ax.text(i, v + 30, f"{CURRENCY}{v:,.0f}", ha="center", fontweight="bold")
                st.pyplot(fig)

        elif section == "Performance des boutiques":
            store_perf = (
                completed.groupby("Store")
                .agg(CA=("TotalPrice", "sum"), Commandes=("TotalPrice", "count"), Panier_moyen=("TotalPrice", "mean"))
                .sort_values("CA", ascending=False)
            )
            store_perf["Part_CA"] = store_perf["CA"] / store_perf["CA"].sum()
            st.dataframe(store_perf.style.format({"CA": "{:,.0f}", "Panier_moyen": "{:,.2f}", "Part_CA": "{:.1%}"}))

            fig, ax1 = plt.subplots(figsize=(8, 4.5))
            ax1.bar(store_perf.index, store_perf["CA"], color=PALETTE[2])
            ax1.set_ylabel("CA")
            ax1.tick_params(axis="x", rotation=20)
            ax2 = ax1.twinx()
            ax2.plot(store_perf.index, store_perf["Panier_moyen"], color="black", marker="D", linewidth=2)
            ax2.set_ylabel("Panier moyen")
            ax2.grid(False)
            st.pyplot(fig)

        elif section == "Catégories & taux de retour":
            cat_perf = (
                completed.groupby("ProductCategory")
                .agg(CA=("TotalPrice", "sum"), Unites=("Quantity", "sum"))
                .sort_values("CA", ascending=False)
            )
            cat_perf["Part_CA"] = cat_perf["CA"] / cat_perf["CA"].sum()
            return_rate = df_f.groupby("ProductCategory")["ReturnFlag"].apply(lambda x: (x == "Returned").mean())
            cat_perf["Taux_retour"] = return_rate
            st.dataframe(
                cat_perf.style.format({"CA": "{:,.0f}", "Part_CA": "{:.1%}", "Taux_retour": "{:.1%}"})
            )

            fig, axes = plt.subplots(1, 2, figsize=(13, 5))
            top_cat = cat_perf.sort_values("CA", ascending=True)
            axes[0].barh(top_cat.index, top_cat["CA"], color=PALETTE[1])
            axes[0].set_title("CA par catégorie")
            ret_sorted = cat_perf.sort_values("Taux_retour", ascending=True)
            colors = ["#c0392b" if v > 0.08 else PALETTE[3] for v in ret_sorted["Taux_retour"]]
            axes[1].barh(ret_sorted.index, ret_sorted["Taux_retour"], color=colors)
            axes[1].set_title("Taux de retour (rouge = alerte > 8%)")
            axes[1].xaxis.set_major_formatter(mticker.PercentFormatter(xmax=1))
            plt.tight_layout()
            st.pyplot(fig)

        elif section == "Canaux & évolution semestrielle":
            channel_perf = (
                completed.groupby("Channel")
                .agg(CA=("TotalPrice", "sum"), Commandes=("TotalPrice", "count"), Panier_moyen=("TotalPrice", "mean"))
                .sort_values("CA", ascending=False)
            )
            channel_perf["Part_CA"] = channel_perf["CA"] / channel_perf["CA"].sum()
            st.dataframe(
                channel_perf.style.format({"CA": "{:,.0f}", "Panier_moyen": "{:,.2f}", "Part_CA": "{:.1%}"})
            )

            half_channel = (
                completed.assign(Half=df_f.loc[completed.index, "Half"])
                .groupby(["Half", "Channel"])["TotalPrice"]
                .sum()
                .unstack()
                .fillna(0)
            )
            fig, ax = plt.subplots(figsize=(8, 4.5))
            half_channel.plot(kind="bar", stacked=True, ax=ax, color=PALETTE[:3])
            ax.set_title("CA par canal et par semestre")
            ax.tick_params(axis="x", rotation=0)
            st.pyplot(fig)

        elif section == "Fidélité & promotions":
            loyalty_perf = completed.groupby("LoyaltyMember").agg(
                CA=("TotalPrice", "sum"), Commandes=("TotalPrice", "count"), Panier_moyen=("TotalPrice", "mean")
            )
            loyalty_perf.index = loyalty_perf.index.map({True: "Membre fidélité", False: "Non-membre"})
            promo_perf = completed.groupby("HasPromo").agg(
                Commandes=("TotalPrice", "count"), Panier_moyen=("TotalPrice", "mean")
            )
            promo_perf.index = promo_perf.index.map({True: "Avec code promo", False: "Sans code promo"})

            col1, col2 = st.columns(2)
            with col1:
                st.dataframe(loyalty_perf.style.format({"CA": "{:,.0f}", "Panier_moyen": "{:,.2f}"}))
            with col2:
                st.dataframe(promo_perf.style.format({"Panier_moyen": "{:,.2f}"}))

            fig, axes = plt.subplots(1, 2, figsize=(11, 4))
            axes[0].bar(loyalty_perf.index, loyalty_perf["Panier_moyen"], color=[PALETTE[4], PALETTE[6]])
            axes[0].set_title("Panier moyen : fidélité")
            axes[1].bar(promo_perf.index, promo_perf["Panier_moyen"], color=[PALETTE[2], PALETTE[7]])
            axes[1].set_title("Panier moyen : promo")
            plt.tight_layout()
            st.pyplot(fig)

            st.info(
                "⚠️ Les commandes avec code promo affichent en général un panier moyen plus faible : "
                "signal que la politique promotionnelle actuelle attire une clientèle sensible au prix "
                "plutôt que d'augmenter la valeur du panier."
            )

        elif section == "Équipe de vente":
            rep_perf = (
                completed.groupby("SalesRep")
                .agg(CA=("TotalPrice", "sum"), Commandes=("TotalPrice", "count"), Panier_moyen=("TotalPrice", "mean"))
                .sort_values("CA", ascending=False)
            )
            st.dataframe(rep_perf.style.format({"CA": "{:,.0f}", "Panier_moyen": "{:,.2f}"}))

            fig, ax = plt.subplots(figsize=(8, 4.5))
            ax.bar(rep_perf.index, rep_perf["Panier_moyen"], color=PALETTE[5])
            ax.axhline(completed["TotalPrice"].mean(), color="black", linestyle="--", label="Moyenne globale")
            ax.set_title("Panier moyen par vendeur/vendeuse")
            ax.tick_params(axis="x", rotation=30)
            ax.legend()
            st.pyplot(fig)

        elif section == "Saisonnalité":
            mois_labels = ["Jan", "Fév", "Mar", "Avr", "Mai", "Juin", "Juil", "Août", "Sep", "Oct", "Nov", "Déc"]
            seasonal = completed.groupby(completed["OrderDate"].dt.month)["TotalPrice"].sum()
            fig, ax = plt.subplots(figsize=(8, 4.5))
            ax.bar([mois_labels[m - 1] for m in seasonal.index], seasonal.values, color=PALETTE[0])
            ax.set_title("CA cumulé par mois")
            st.pyplot(fig)

# ---------------------------------------------------------------------------
# Onglet Résumé exécutif
# ---------------------------------------------------------------------------
with tab_summary:
    st.markdown(
        """
## 📄 Résumé exécutif

**Contexte.** KinTopFashion exploite 5 points de vente à Kinshasa. L'analyse porte sur 500 commandes
enregistrées entre juin 2024 et décembre 2025, tous canaux confondus (magasin, en ligne, téléphone).

**Chiffres clés (sur l'ensemble des données) :**
- Chiffre d'affaires encaissé (commandes complétées) : **≈ 69 944 $**, panier moyen **≈ 165 $**.
- **84,6 %** des commandes aboutissent ; **15,4 %** échouent (attente 8,2 %, retour 4,6 %, annulation 2,6 %),
  soit **≈ 11 158 $** de CA potentiel non sécurisé.
- **Coat** et **Jacket** génèrent à eux seuls **≈ 34 %** du CA.
- **Gombe Flagship** est la boutique la plus performante (**≈ 23 300 $**), soit **4,5x** la moins bonne,
  **Limete Boutique** (**≈ 5 170 $**).
- **In-store** reste dominant (**63 %** du CA), **Online** progresse (**34 %**), le **téléphone** est marginal.
- Le programme de fidélité fonctionne (panier moyen **+4,6 %**) mais ne concerne que **28 %** des commandes.
- Les **codes promo** sont associés à un panier moyen **plus faible** (≈141 $ vs 170 $).
- Écart de panier moyen entre vendeurs : **123 $ à 205 $**. Catégories à retours élevés : **Scarf, Shirt, Sweater**.
- Tendance **baissière du CA sur 2025** par rapport au pic de fin 2024.

**Message clé.** L'activité est rentable et structurée, mais **≈14 % du CA potentiel** se perd en
attente/retours/annulations, et plusieurs leviers de croissance restent sous-exploités.
        """
    )

# ---------------------------------------------------------------------------
# Onglet Recommandations & conclusion
# ---------------------------------------------------------------------------
with tab_reco:
    st.markdown(
        """
## 🎯 5 recommandations stratégiques

**1. Sécuriser le chiffre d'affaires "à risque" (≈ 11 200 $, 14 % du CA potentiel)**
Suivi actif des commandes en attente + relance client sous 24-48h ; analyser les retours sur
Scarf, Shirt, Sweater (taux > 8 %). *Objectif : taux de commandes non abouties 15,4 % → ~7-8 % en 2 trimestres.*

**2. Diffuser les bonnes pratiques de Gombe Flagship**
Auditer merchandising/assortiment/affluence, répliquer sur Limete Boutique et Ngaliema Outlet.
*Objectif : +20 % de CA sur les 2 boutiques les plus faibles en 6 mois.*

**3. Concentrer l'offre sur les catégories gagnantes, sécuriser les catégories à risque**
Garantir la disponibilité de Coat/Jacket toute l'année ; revoir qualité/fit de Scarf, Shirt, Sweater.
*Objectif : +10 % de CA sur le top 3 catégories sans hausse du taux de retour.*

**4. Refondre la politique de promotions et de fidélité**
Remplacer les codes promo génériques par des offres ciblées liées à la fidélité (qui, elle, augmente le panier).
*Objectif : fidélité de 28 % à 40 % des commandes en 1 an, sans baisse du panier moyen.*

**5. Renforcer le digital et homogénéiser la performance commerciale**
Online déjà performant (panier proche de l'In-store) ; former l'équipe pour réduire l'écart de panier moyen (+66 %).
*Objectif : +25 % de CA online en 1 an ; écart de panier moyen entre vendeurs < 30 %.*

---

## ✅ Conclusion business orientée action

**Plan à 90 jours :**
1. **Sem. 1-2** — Tableau de suivi hebdo des commandes `Pending` + relance client.
2. **Sem. 2-4** — Audit Gombe Flagship, plan de mise à niveau pour Limete Boutique et Ngaliema Outlet.
3. **Mois 2** — Revoir fiches produit / guide des tailles pour Scarf, Shirt, Sweater.
4. **Mois 2-3** — Offres ciblées liées à la fidélité, suivi mensuel du panier moyen.
5. **Mois 3** — Formation commerciale, top performer comme référent interne.

**Indicateur de succès à 6 mois :** taux de complétion **85 % → 92 %+**, CA mensuel moyen au-dessus
du pic de décembre 2024, taux de retour global maintenu sous 5 %.
        """
    )

st.markdown("---")
st.caption("Dashboard généré à partir du notebook `KinTopFashion_Analysis.ipynb` — projet KinTopFashion.")
