# Projet GTD : préparation des données
# On lit le fichier Kaggle, on garde les variables utiles, on traite les valeurs manquantes,
# on traduit les modalités en français et on enregistre un fichier nettoyé : data/gtd_propre.csv
# Lancement depuis le dossier Projet_GTD : python gtd_preparation.py

import numpy as np
import pandas as pd

# 1. Lecture du fichier brut
df = pd.read_csv("data/globalterrorismdb_0718dist.csv", encoding="latin-1", low_memory=False)
print("Dimensions du fichier brut :", df.shape)
print("Identifiants en double :", df["eventid"].duplicated().sum())

# 2. Choix des variables : 30 sur 135 (les autres sont du texte libre ou presque vides)
colonnes = ["eventid", "iyear", "imonth", "iday", "extended", "country_txt", "region_txt",
            "city", "latitude", "longitude", "crit1", "crit2", "crit3", "doubtterr",
            "multiple", "success", "suicide", "attacktype1_txt", "targtype1_txt",
            "natlty1_txt", "gname", "nperps", "claimed", "weaptype1_txt", "nkill",
            "nwound", "property", "ishostkid", "nkillter", "dbsource"]
df = df[colonnes]
print("\nValeurs manquantes :")
print(df.isnull().sum().sort_values(ascending=False).head(12))

# 3. Valeurs manquantes
# -9 et -99 veulent dire « inconnu » : on les remplace par NaN
for colonne in ["claimed", "nperps", "property", "ishostkid", "doubtterr"]:
    df[colonne] = df[colonne].replace([-9, -99], np.nan)

# un mois ou un jour égal à 0 est inconnu
df["imonth"] = df["imonth"].replace(0, np.nan)
df["iday"] = df["iday"].replace(0, np.nan)

# une longitude hors de [-180, 180] est une erreur de saisie
df.loc[(df["longitude"] < -180) | (df["longitude"] > 180), "longitude"] = np.nan

# les morts et blessés inconnus restent vides : la moyenne inventerait des morts
# (les totaux de morts sont donc des minimums)
df["victimes"] = df["nkill"].fillna(0) + df["nwound"].fillna(0)

# 4. Traduction en français
regions = {
    "Middle East & North Africa": "Moyen-Orient et Afrique du Nord",
    "South Asia": "Asie du Sud",
    "Sub-Saharan Africa": "Afrique subsaharienne",
    "South America": "Amérique du Sud",
    "Western Europe": "Europe de l'Ouest",
    "Southeast Asia": "Asie du Sud-Est",
    "Central America & Caribbean": "Amérique centrale et Caraïbes",
    "Eastern Europe": "Europe de l'Est",
    "North America": "Amérique du Nord",
    "East Asia": "Asie de l'Est",
    "Central Asia": "Asie centrale",
    "Australasia & Oceania": "Océanie",
}
# les 12 régions regroupées en 6 grandes régions
grandes_regions = {
    "Moyen-Orient et Afrique du Nord": "Moyen-Orient et Afrique du Nord",
    "Asie du Sud": "Asie du Sud",
    "Afrique subsaharienne": "Afrique subsaharienne",
    "Amérique du Sud": "Amériques",
    "Amérique centrale et Caraïbes": "Amériques",
    "Amérique du Nord": "Amériques",
    "Europe de l'Ouest": "Europe",
    "Europe de l'Est": "Europe",
    "Asie du Sud-Est": "Asie-Pacifique et autres",
    "Asie de l'Est": "Asie-Pacifique et autres",
    "Asie centrale": "Asie-Pacifique et autres",
    "Océanie": "Asie-Pacifique et autres",
}
attaques = {
    "Bombing/Explosion": "Attentat à l'explosif",
    "Armed Assault": "Attaque armée",
    "Assassination": "Assassinat",
    "Hostage Taking (Kidnapping)": "Enlèvement",
    "Facility/Infrastructure Attack": "Attaque d'infrastructure",
    "Unknown": "Inconnu",
    "Unarmed Assault": "Agression sans arme",
    "Hostage Taking (Barricade Incident)": "Prise d'otages retranchée",
    "Hijacking": "Détournement",
}
cibles = {
    "Private Citizens & Property": "Civils et biens privés",
    "Military": "Armée",
    "Police": "Police",
    "Government (General)": "Gouvernement",
    "Business": "Entreprises",
    "Transportation": "Transports",
    "Utilities": "Réseaux (énergie, eau)",
    "Unknown": "Inconnu",
    "Religious Figures/Institutions": "Lieux et figures religieux",
    "Educational Institution": "Établissements scolaires",
    "Government (Diplomatic)": "Diplomatie",
    "Terrorists/Non-State Militia": "Groupes armés non étatiques",
    "Journalists & Media": "Journalistes et médias",
    "Violent Political Party": "Partis politiques violents",
    "Airports & Aircraft": "Aéroports et avions",
    "Telecommunication": "Télécommunications",
    "NGO": "ONG",
    "Tourists": "Touristes",
    "Maritime": "Maritime",
    "Food or Water Supply": "Eau et alimentation",
    "Abortion Related": "Lié à l'avortement",
    "Other": "Autre",
}
armes = {
    "Explosives": "Explosifs",
    "Firearms": "Armes à feu",
    "Unknown": "Inconnue",
    "Incendiary": "Incendiaire",
    "Melee": "Arme blanche",
    "Chemical": "Chimique",
    "Sabotage Equipment": "Sabotage",
    "Vehicle (not to include vehicle-borne explosives, i.e., car or truck bombs)": "Véhicule bélier",
    "Other": "Autre",
    "Biological": "Biologique",
    "Fake Weapons": "Fausse arme",
    "Radiological": "Radiologique",
}
# seuls les groupes et les pays affichés dans les graphiques sont traduits
groupes = {
    "Unknown": "Auteur inconnu",
    "Islamic State of Iraq and the Levant (ISIL)": "État islamique (EI)",
    "Shining Path (SL)": "Sentier lumineux (Pérou)",
    "Liberation Tigers of Tamil Eelam (LTTE)": "Tigres tamouls (Sri Lanka)",
    "Al-Shabaab": "Al-Shabaab (Somalie)",
    "Farabundo Marti National Liberation Front (FMLN)": "FMLN (Salvador)",
    "Nicaraguan Democratic Force (FDN)": "FDN (Nicaragua)",
    "Tehrik-i-Taliban Pakistan (TTP)": "Taliban pakistanais (TTP)",
    "Revolutionary Armed Forces of Colombia (FARC)": "FARC (Colombie)",
}
pays = {"Iraq": "Irak", "India": "Inde", "Colombia": "Colombie", "Peru": "Pérou", "El Salvador": "Salvador",
        "Syria": "Syrie", "Somalia": "Somalie", "Yemen": "Yémen", "Algeria": "Algérie"}

df["region"] = df["region_txt"].map(regions)
df["grande_region"] = df["region"].map(grandes_regions)
df["pays"] = df["country_txt"].replace(pays)
df["type_attaque"] = df["attacktype1_txt"].map(attaques)
df["cible"] = df["targtype1_txt"].map(cibles)
df["arme"] = df["weaptype1_txt"].map(armes)
df["groupe"] = df["gname"].replace(groupes)

# 5. Nouvelles variables
df["decennie"] = (df["iyear"] // 10) * 10
df["periode"] = df["decennie"].astype(str) + "-" + (df["decennie"] + 9).astype(str)
df["periode"] = df["periode"].replace("2010-2019", "2010-2017")   # la base s'arrête en 2017
df["auteur_connu"] = df["gname"] != "Unknown"
df["definition_stricte"] = (df["crit1"] == 1) & (df["crit2"] == 1) & (df["crit3"] == 1) & (df["doubtterr"] == 0)

df = df.rename(columns={
    "iyear": "annee", "imonth": "mois", "nkill": "morts", "nwound": "blesses", "success": "succes",
    "property": "degats_materiels", "extended": "plus_de_24h", "claimed": "revendiquee",
    "nperps": "nb_auteurs", "nkillter": "auteurs_tues",
})
df = df[["eventid", "annee", "mois", "decennie", "periode", "pays", "region", "grande_region",
         "latitude", "longitude", "type_attaque", "cible", "arme", "groupe", "auteur_connu",
         "morts", "blesses", "victimes", "suicide", "succes", "multiple", "degats_materiels",
         "plus_de_24h", "revendiquee", "nb_auteurs", "auteurs_tues", "definition_stricte"]]

# 6. Vérification et enregistrement
df.info()
print(df[["morts", "blesses", "victimes"]].describe())
print("Régions non traduites :", df["region"].isnull().sum())
print("Attaques :", len(df), "| morts (minimum) :", df["morts"].sum(), "| blessés :", df["blesses"].sum())
df.to_csv("data/gtd_propre.csv", index=False)
print("Fichier enregistré : data/gtd_propre.csv")
