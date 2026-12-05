# Projet GTD : figures du rapport et de la présentation
# Lit data/gtd_propre.csv (créé par gtd_preparation.py) et enregistre les graphiques dans le dossier figures
# Lancement depuis le dossier Projet_GTD : python figures.py

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

df = pd.read_csv("data/gtd_propre.csv", low_memory=False)
annees = range(1970, 2018)   # l'année 1993 n'existe pas dans la base : elle restera vide sur les courbes


def classe(morts):
    if morts == 0:
        return "Aucun mort"
    elif morts <= 5:
        return "1 à 5"
    elif morts <= 20:
        return "6 à 20"
    elif morts <= 100:
        return "21 à 100"
    else:
        return "Plus de 100"


# Figure 1 : valeurs manquantes par variable et par période
variables = ["morts", "blesses", "latitude", "mois", "degats_materiels", "auteurs_tues", "revendiquee", "nb_auteurs"]
manquants = df[variables].isnull().groupby(df["periode"]).mean() * 100
fig, ax = plt.subplots(figsize=(7, 4))
sns.heatmap(manquants.T, annot=True, fmt=".0f", cmap="Reds", ax=ax)
ax.set_title("% de valeurs manquantes par variable et par période")
plt.savefig("figures/fig01_valeurs_manquantes.png", dpi=200, bbox_inches="tight")
plt.close()

# Figure 2 : attaques et morts par an (deux graphiques, pas de double axe)
attaques_an = df.groupby("annee").size().reindex(annees)
morts_an = df.groupby("annee")["morts"].sum().reindex(annees)
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7, 5), sharex=True)
ax1.plot(attaques_an.index, attaques_an.values, color="black")
ax1.set_title("Attaques par an")
ax2.plot(morts_an.index, morts_an.values, color="red")
ax2.set_title("Morts par an")
ax2.text(2014, morts_an[2014], " 2014 : " + str(int(morts_an[2014])), fontsize=9)
ax2.set_xlabel("Année")
plt.savefig("figures/fig02_attaques_morts_par_an.png", dpi=200, bbox_inches="tight")
plt.close()

# Figure 3 : part des attaques de chaque grande région, par période
table = df.pivot_table(index="periode", columns="grande_region", values="eventid", aggfunc="count")
nb_attaques = df.groupby("periode").size()
for colonne in table.columns:
    table[colonne] = table[colonne] / nb_attaques * 100
fig, ax = plt.subplots(figsize=(7, 4))
table.plot(kind="bar", stacked=True, ax=ax)
ax.set_title("Part des attaques par grande région (%)")
ax.set_xlabel("")
ax.legend(fontsize=8, loc="upper left", bbox_to_anchor=(1, 1))
plt.savefig("figures/fig03_part_attaques_regions.png", dpi=200, bbox_inches="tight")
plt.close()

# Figure 4 : chaque attaque est un point (longitude, latitude) ; centre moyen des attaques par décennie
centres = df.groupby("periode")[["latitude", "longitude"]].mean()
fig, ax = plt.subplots(figsize=(7, 4))
ax.scatter(df["longitude"], df["latitude"], s=0.2, color="gray", alpha=0.3)
ax.plot(centres["longitude"], centres["latitude"], color="red", marker="o")
for i, periode in enumerate(centres.index):
    decalage = 5 if i % 2 == 0 else -10   # une étiquette au-dessus, la suivante en dessous
    ax.text(centres["longitude"][periode], centres["latitude"][periode] + decalage, periode, fontsize=8)
ax.set_title("Attaques et centre moyen des attaques par décennie")
ax.set_xlabel("Longitude")
ax.set_ylabel("Latitude")
plt.savefig("figures/fig04_centre_des_attaques.png", dpi=200, bbox_inches="tight")
plt.close()

# Figure 5 : part des morts de chaque période par région
morts_region = df.pivot_table(index="region", columns="periode", values="morts", aggfunc="sum")
morts_region = morts_region / morts_region.sum() * 100
fig, ax = plt.subplots(figsize=(7, 5))
sns.heatmap(morts_region, annot=True, fmt=".0f", cmap="Reds", ax=ax)
ax.set_title("% des morts de la période par région")
plt.savefig("figures/fig05_heatmap_regions_periodes.png", dpi=200, bbox_inches="tight")
plt.close()

# Figure 6 : classes de gravité, part des attaques et part des morts
connus = df[df["morts"].notnull()].copy()
connus["classe"] = connus["morts"].apply(classe)
ordre = ["Aucun mort", "1 à 5", "6 à 20", "21 à 100", "Plus de 100"]
classes = pd.DataFrame({
    "Part des attaques": connus["classe"].value_counts() / len(connus) * 100,
    "Part des morts": connus.groupby("classe")["morts"].sum() / connus["morts"].sum() * 100,
}).loc[ordre]
fig, ax = plt.subplots(figsize=(7, 4))
classes.plot(kind="bar", color=["gray", "red"], ax=ax)
ax.set_title("Classes de gravité (%)")
ax.set_xlabel("Nombre de morts de l'attaque")
plt.xticks(rotation=0)
plt.savefig("figures/fig06_classes_gravite.png", dpi=200, bbox_inches="tight")
plt.close()

# Figure 7 : part cumulée des morts, attaques rangées de la plus meurtrière à la moins meurtrière
tri = df["morts"].dropna().sort_values(ascending=False)
cumul = np.cumsum(tri.values) / tri.sum() * 100
part_attaques = np.arange(1, len(tri) + 1) / len(tri) * 100
fig, ax = plt.subplots(figsize=(7, 4))
ax.plot(part_attaques, cumul, color="red")
for p in [1, 10]:
    i = int(len(tri) * p / 100) - 1
    ax.scatter(p, cumul[i], color="red")
    ax.text(p + 2, cumul[i] - 6, str(p) + " % des attaques : " + str(round(cumul[i], 1)) + " % des morts", fontsize=9)
ax.set_title("Part cumulée des morts")
ax.set_xlabel("% des attaques (de la plus meurtrière à la moins meurtrière)")
ax.set_ylabel("% cumulé des morts")
plt.savefig("figures/fig07_part_cumulee_morts.png", dpi=200, bbox_inches="tight")
plt.close()

# Figure 8 : les 10 pays les plus touchés (les 5 premiers en rouge)
morts_pays = df.groupby("pays")["morts"].sum().sort_values(ascending=False)
part_top5 = morts_pays.head(5).sum() / morts_pays.sum() * 100
fig, ax = plt.subplots(figsize=(7, 4))
ax.barh(morts_pays.head(10).index[::-1], morts_pays.head(10).values[::-1], color=["gray"] * 5 + ["red"] * 5)
ax.set_title("Les 10 pays les plus touchés : les 5 premiers font " + str(round(part_top5, 1)) + " % des morts")
ax.set_xlabel("Morts de 1970 à 2017")
plt.savefig("figures/fig08_top10_pays.png", dpi=200, bbox_inches="tight")
plt.close()

# Figure 9 : boîtes à moustaches des morts par attaque mortelle, selon le type d'attaque
mortelles = df[df["morts"] > 0]
fig, ax = plt.subplots(figsize=(7, 4))
sns.boxplot(data=mortelles, x="morts", y="type_attaque", color="lightgray", ax=ax)
ax.set_xscale("log")   # de 1 à 1 570 morts : sans échelle logarithmique les boîtes seraient écrasées
ax.set_title("Morts par attaque mortelle (échelle logarithmique)")
ax.set_xlabel("Morts")
ax.set_ylabel("")
plt.savefig("figures/fig09_boxplot_types_attaque.png", dpi=200, bbox_inches="tight")
plt.close()

# Figure 10 : part des attaques et part des morts par type d'attaque
types = pd.DataFrame({
    "Part des attaques": df["type_attaque"].value_counts() / len(df) * 100,
    "Part des morts": df.groupby("type_attaque")["morts"].sum() / df["morts"].sum() * 100,
}).sort_values("Part des attaques")
fig, ax = plt.subplots(figsize=(7, 4))
types.plot(kind="barh", color=["gray", "red"], ax=ax)
ax.set_title("Types d'attaque (%)")
ax.set_ylabel("")
plt.savefig("figures/fig10_types_attaque.png", dpi=200, bbox_inches="tight")
plt.close()

# Figure 11 : attentats-suicides par an
suicides = df[df["suicide"] == 1]
part_att = round(len(suicides) / len(df) * 100, 1)
part_morts = round(suicides["morts"].sum() / df["morts"].sum() * 100, 1)
suicides_an = suicides.groupby("annee").size()
fig, ax = plt.subplots(figsize=(7, 3.5))
ax.bar(suicides_an.index, suicides_an.values, color="red")
ax.set_title("Attentats-suicides par an : " + str(part_att) + " % des attaques, " + str(part_morts) + " % des morts")
ax.set_xlabel("Année")
plt.savefig("figures/fig11_attentats_suicides.png", dpi=200, bbox_inches="tight")
plt.close()

# Figure 12 : part des attaques visant chaque cible, par période (8 cibles principales)
cibles = df.pivot_table(index="cible", columns="periode", values="eventid", aggfunc="count")
cibles = cibles / cibles.sum() * 100
principales = df[df["cible"] != "Inconnu"]["cible"].value_counts().head(8).index
fig, ax = plt.subplots(figsize=(7, 4))
sns.heatmap(cibles.loc[principales], annot=True, fmt=".0f", cmap="Reds", ax=ax)
ax.set_title("% des attaques de la période visant chaque cible")
plt.savefig("figures/fig12_cibles_periodes.png", dpi=200, bbox_inches="tight")
plt.close()

# Figure 13 : les 10 groupes les plus meurtriers
groupes = df[df["auteur_connu"]].groupby("groupe")["morts"].sum().sort_values(ascending=False).head(10)
fig, ax = plt.subplots(figsize=(7, 4))
ax.barh(groupes.index[::-1], groupes.values[::-1], color="red")
ax.set_title("Les 10 groupes les plus meurtriers")
ax.set_xlabel("Morts attribués de 1970 à 2017")
plt.savefig("figures/fig13_top10_groupes.png", dpi=200, bbox_inches="tight")
plt.close()

# Figure 14 : part des attaques sans auteur identifié, par an
inconnu = (1 - df.groupby("annee")["auteur_connu"].mean()).reindex(annees) * 100
fig, ax = plt.subplots(figsize=(7, 3.5))
ax.plot(inconnu.index, inconnu.values, color="red")
ax.set_ylim(0, 100)
ax.set_title("% des attaques sans auteur identifié")
ax.set_xlabel("Année")
plt.savefig("figures/fig14_auteur_inconnu.png", dpi=200, bbox_inches="tight")
plt.close()

# Figure 15 : matrice de corrélation (comme dans le TD)
correlation = df[["morts", "blesses", "suicide", "succes", "multiple", "degats_materiels",
                  "plus_de_24h", "revendiquee", "annee"]].corr()
fig, ax = plt.subplots(figsize=(7, 6))
sns.heatmap(correlation, annot=True, fmt=".2f", cmap="coolwarm", ax=ax)
ax.set_title("Matrice de corrélation")
plt.savefig("figures/fig15_correlations.png", dpi=200, bbox_inches="tight")
plt.close()

# Figure 16 : France, attaques et morts par période
france = df[df["pays"] == "France"]
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9, 3.5))
france.groupby("periode").size().plot(kind="bar", color="gray", ax=ax1)
ax1.set_title("Attaques en France")
ax1.set_xlabel("")
france.groupby("periode")["morts"].sum().plot(kind="bar", color="red", ax=ax2)
ax2.set_title("Morts en France")
ax2.set_xlabel("")
plt.savefig("figures/fig16_france.png", dpi=200, bbox_inches="tight")
plt.close()

print("16 figures enregistrées dans le dossier figures")
