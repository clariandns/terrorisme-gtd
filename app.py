# Projet GTD : dashboard Streamlit
# Le terrorisme mondial de 1970 à 2017 (Global Terrorism Database)
# Lancement depuis le dossier Projet_GTD : streamlit run app.py (après python gtd_preparation.py)

from pathlib import Path

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns


@st.cache_data   # le fichier (37 Mo) n'est lu qu'une fois, pas à chaque mouvement du curseur
def charger():
    return pd.read_csv(Path(__file__).parent / "data" / "gtd_propre.csv", low_memory=False)


def nombre(n):
    return f"{int(n):,}".replace(",", " ")


df = charger()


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


# Titre, problématique et choix de la période
st.title("Terrorisme mondial 1970-2017 : une violence qui se déplace et se concentre")
st.write("**Problématique :** entre 1970 et 2017, le terrorisme s'est-il concentré sur quelques territoires, "
         "quelques modes opératoires et quelques groupes, et comment les institutions publiques peuvent-elles "
         "s'en servir pour mieux cibler la prévention ?")
st.write("Source : Global Terrorism Database (START, université du Maryland), via Kaggle.")

annees = st.slider("Période étudiée", 1970, 2017, (1970, 2017))
strict = st.checkbox("Définition stricte du terrorisme : les trois critères de la base sont remplis "
                     "et le codeur n'a pas de doute")
d = df[(df["annee"] >= annees[0]) & (df["annee"] <= annees[1])]
if strict:
    d = d[d["definition_stricte"]]
if len(d) == 0:
    st.write("Aucune attaque sur cette période (l'année 1993 manque dans la source).")
    st.stop()

c1, c2, c3, c4 = st.columns(4)
c1.metric("Attaques", nombre(len(d)))
c2.metric("Morts (minimum)", nombre(d["morts"].sum()), help="Les bilans inconnus sont exclus.")
c3.metric("Blessés (minimum)", nombre(d["blesses"].sum()))
c4.metric("Pays touchés", d["pays"].nunique())

# 1. Les données
st.header("1. Les données")
st.write("La base contient 181 691 attaques et 135 variables ; on en garde 30. Les codes -9 et -99 (inconnu) "
         "deviennent des valeurs manquantes, les morts inconnus restent vides et l'année 1993 manque.")
st.dataframe(d.head(10))
st.write(d[["morts", "blesses", "victimes"]].describe())

manquants = d.isnull().sum() / len(d) * 100
manquants = manquants[manquants > 0].sort_values()
fig, ax = plt.subplots()
ax.barh(manquants.index, manquants.values, color="red")
ax.set_title("% de valeurs manquantes par variable")
st.pyplot(fig)
st.write("*Pourquoi ce graphique : des barres comparent facilement le % de manquants entre variables.*")

# 2. Quand ?
st.header("2. Quand ? Un pic en 2014")
attaques_an = d.groupby("annee").size()
morts_an = d.groupby("annee")["morts"].sum()

fig, ax = plt.subplots()
ax.plot(attaques_an.index, attaques_an.values, color="black")
ax.set_title("Attaques par an")
ax.set_xlabel("Année")
st.pyplot(fig)

fig, ax = plt.subplots()
ax.plot(morts_an.index, morts_an.values, color="red")
ax.set_title("Morts par an")
ax.set_xlabel("Année")
st.pyplot(fig)
st.write("*Pourquoi ces graphiques : une courbe montre l'évolution dans le temps ; deux graphiques séparés "
         "plutôt qu'un seul avec deux axes.*")

# 3. Où ?
st.header("3. Où ? Le terrorisme a changé de continent")
table = d.pivot_table(index="periode", columns="grande_region", values="eventid", aggfunc="count")
nb_attaques = d.groupby("periode").size()
for colonne in table.columns:
    table[colonne] = table[colonne] / nb_attaques * 100
fig, ax = plt.subplots()
table.plot(kind="bar", stacked=True, ax=ax)
ax.set_title("Part des attaques par grande région (%)")
ax.legend(fontsize=7, loc="upper left", bbox_to_anchor=(1, 1))
st.pyplot(fig)
st.write("*Pourquoi ce graphique : des barres empilées montrent le partage entre régions, période par période.*")

centres = d.groupby("periode")[["latitude", "longitude"]].mean()
fig, ax = plt.subplots()
ax.scatter(d["longitude"], d["latitude"], s=0.2, color="gray", alpha=0.3)
ax.plot(centres["longitude"], centres["latitude"], color="red", marker="o")
ax.set_title("Chaque point est une attaque ; en rouge, le centre moyen par décennie")
ax.set_xlabel("Longitude")
ax.set_ylabel("Latitude")
st.pyplot(fig)
st.dataframe(centres.round(1))
st.write("*Pourquoi ce graphique : avec la longitude et la latitude, le nuage de points dessine la carte du "
         "monde ; le centre moyen de chaque décennie montre le déplacement vers l'est.*")

morts_pays = d.groupby("pays")["morts"].sum().sort_values(ascending=False)
st.write("Les 5 pays les plus touchés font", round(morts_pays.head(5).sum() / morts_pays.sum() * 100, 1),
         "% des morts.")
st.bar_chart(morts_pays.head(10))

# 4. Combien ?
st.header("4. Combien ? Peu d'attaques font la plupart des morts")
tri = d["morts"].dropna().sort_values(ascending=False)
st.write("Attaques sans aucun mort :", round((tri == 0).mean() * 100, 1), "%")
st.write("Part des morts due au 1 % d'attaques les plus meurtrières :",
         round(tri.head(int(len(tri) * 0.01)).sum() / tri.sum() * 100, 1), "%")

connus = d[d["morts"].notnull()].copy()
connus["classe"] = connus["morts"].apply(classe)
ordre = ["Aucun mort", "1 à 5", "6 à 20", "21 à 100", "Plus de 100"]
classes = pd.DataFrame({
    "Part des attaques": connus["classe"].value_counts() / len(connus) * 100,
    "Part des morts": connus.groupby("classe")["morts"].sum() / connus["morts"].sum() * 100,
}).reindex(ordre)
fig, ax = plt.subplots()
classes.plot(kind="bar", color=["gray", "red"], ax=ax)
ax.set_title("Classes de gravité (%)")
plt.xticks(rotation=0)
st.pyplot(fig)
st.write("*Pourquoi ce graphique : des barres côte à côte comparent le poids de chaque classe dans les "
         "attaques et dans les morts.*")

# 5. Comment ?
st.header("5. Comment ? Les modes les plus fréquents ne sont pas les plus meurtriers")
types = pd.DataFrame({
    "Part des attaques": d["type_attaque"].value_counts() / len(d) * 100,
    "Part des morts": d.groupby("type_attaque")["morts"].sum() / d["morts"].sum() * 100,
}).sort_values("Part des attaques")
fig, ax = plt.subplots()
types.plot(kind="barh", color=["gray", "red"], ax=ax)
ax.set_title("Types d'attaque (%)")
st.pyplot(fig)

suicides = d[d["suicide"] == 1]
st.write("Attentats-suicides :", round(len(suicides) / len(d) * 100, 1), "% des attaques mais",
         round(suicides["morts"].sum() / d["morts"].sum() * 100, 1), "% des morts.")

cibles = d.pivot_table(index="cible", columns="periode", values="eventid", aggfunc="count")
cibles = cibles / cibles.sum() * 100
fig, ax = plt.subplots()
sns.heatmap(cibles.loc[d["cible"].value_counts().head(8).index], annot=True, fmt=".0f", cmap="Reds", ax=ax)
ax.set_title("% des attaques de la période visant chaque cible")
st.pyplot(fig)
st.write("*Pourquoi ce graphique : une heatmap croise cible et période ; on voit la montée des civils.*")

# 6. Qui ?
st.header("6. Qui ? Une attaque sur deux sans auteur identifié")
groupes = d[d["auteur_connu"]].groupby("groupe")["morts"].sum().sort_values(ascending=False).head(10)
fig, ax = plt.subplots()
ax.barh(groupes.index[::-1], groupes.values[::-1], color="red")
ax.set_title("Les 10 groupes les plus meurtriers")
st.pyplot(fig)

inconnu = (1 - d.groupby("annee")["auteur_connu"].mean()) * 100
fig, ax = plt.subplots()
ax.plot(inconnu.index, inconnu.values, color="red")
ax.set_ylim(0, 100)
ax.set_title("% des attaques sans auteur identifié")
st.pyplot(fig)

# 7. Et la France ?
st.header("7. Et la France ? Moins d'attentats, mais plus meurtriers")
france = d[d["pays"] == "France"]
resume = pd.DataFrame({"Attaques": france.groupby("periode").size(),
                       "Morts": france.groupby("periode")["morts"].sum()})
resume["Morts par attaque"] = (resume["Morts"] / resume["Attaques"]).round(2)
st.dataframe(resume)
st.bar_chart(resume[["Attaques", "Morts"]])

# 8. Conclusion
st.header("8. Conclusion")
st.write("Le terrorisme s'est déplacé vers le Moyen-Orient et l'Asie du Sud, et il s'est concentré : peu de "
         "pays, peu de groupes et peu d'attaques font la plupart des morts.")
st.write("**Cinq leviers pour les institutions publiques :**\n"
         "1. Piloter par la gravité, pas seulement par le nombre d'attaques.\n"
         "2. Suivre chaque année la concentration et le déplacement.\n"
         "3. Investir dans l'attribution et le partage de données.\n"
         "4. Protéger les lieux ouverts au public et préparer les crises à victimes multiples.\n"
         "5. Vérifier la qualité des données avant de comparer des périodes.")
st.write("*Limites : sources de presse, changements de collecte en 1998 et 2012, année 1993 absente, "
         "totaux de morts minimums.*")

plt.close("all")   # sinon chaque mouvement du curseur garde 9 figures de plus en mémoire
