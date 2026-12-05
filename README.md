# Terrorisme mondial 1970-2017 : une violence qui se déplace et se concentre

Analyse de la Global Terrorism Database (181 691 attaques, 135 variables) et dashboard Streamlit pour répondre à une question : le terrorisme s'est-il concentré sur quelques territoires, quelques modes opératoires et quelques groupes, et comment les institutions publiques peuvent-elles s'en servir pour cibler la prévention ?

Projet du cours Visualisation de données, ESIEE Paris (E4), novembre 2026. Auteur : Clarian DENIS.

![Le dashboard : curseur de période, définition stricte et chiffres clés](docs/capture.png)

## Ce que disent les données

- **Un pic en 2014** : 44 490 morts, 5,4 fois plus qu'en 2011, puis une baisse de 40,6 % jusqu'en 2017.
- **Un déplacement** : l'Europe de l'Ouest passe de 47,3 % à 2,1 % des attaques, le Moyen-Orient et l'Asie du Sud de 11,5 % à 71,6 %.
- **Une concentration** : cinq pays font 44,6 % des morts (70,7 % depuis 2010), et 1 % des attaques font 28,5 % des morts.
- **Un mode opératoire à part** : l'attentat-suicide représente 3,7 % des attaques et 16,3 % des morts.
- **Un angle mort** : 45,6 % des attaques n'ont pas d'auteur identifié.

![Attaques et morts par an](figures/fig02_attaques_morts_par_an.png)

![Déplacement du centre des attaques](figures/fig04_centre_des_attaques.png)

![Part cumulée des morts](figures/fig07_part_cumulee_morts.png)

## Des choix de données assumés

La qualité des données décide de ce qu'on a le droit de conclure. Chaque choix est écrit dans `gtd_preparation.py` :

- Les codes -9 et -99 signifient « inconnu » : ils deviennent des valeurs manquantes au lieu d'être comptés comme des nombres.
- Les morts inconnus restent vides. Les remplacer par la moyenne (2,4) aurait ajouté 24 785 morts fictifs ; les totaux affichés sont donc des minimums, et le dashboard le dit.
- L'année 1993 est absente de la source et la collecte a changé en 1998 et en 2012 : les comparaisons entre périodes sont à lire avec cette réserve.
- Le dashboard propose une définition stricte du terrorisme (les trois critères de la base remplis, sans doute du codeur). Elle retient 138 879 attaques sur 181 691 et permet de vérifier que les conclusions ne dépendent pas des cas litigieux.

## Lancer le projet

Les données ne sont pas dans le dépôt : leur licence n'autorise pas la redistribution. Télécharger `globalterrorismdb_0718dist.csv` sur [Kaggle](https://www.kaggle.com/datasets/START-UMD/gtd) et le placer dans `data/`.

```bash
pip install -r requirements.txt
```

```bash
python gtd_preparation.py
```

```bash
streamlit run app.py
```

```bash
python figures.py
```

## Fichiers

| Fichier | Rôle |
|---|---|
| `gtd_preparation.py` | Nettoyage : variables retenues, valeurs manquantes, traductions, nouvelles variables. Crée `data/gtd_propre.csv` |
| `app.py` | Dashboard Streamlit : une section par question, un curseur de période, la définition stricte en option |
| `figures.py` | Les 16 figures du rapport et de la présentation, dans `figures/` |
| `livrables/` | [Rapport](livrables/Rapport_GTD_Clarian_DENIS.pdf) (26 pages) et [présentation](livrables/Presentation_GTD_Clarian_DENIS.pdf) (19 diapositives) en PDF, fiche d'oral |

## Limites

Les sources sont des articles de presse, donc la couverture varie selon les pays et les époques. Le centre moyen des attaques est un repère visuel, pas un lieu réel.

Source : National Consortium for the Study of Terrorism and Responses to Terrorism (START), université du Maryland, Global Terrorism Database.
