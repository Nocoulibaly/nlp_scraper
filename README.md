# NLP-SCRAPER NOCOULIBALY (fait le 26/01/2025)

Le projet vise à développer une plateforme de veille d'actualité enrichie par le traitement du langage naturel (NLP). Ce système permet de collecter, analyser et enrichir des articles d'actualité provenant de différents flux RSS, avec des fonctionnalités telles que la détection d'entités, l'analyse des sujets et des sentiments, ainsi que la mise en évidence de scandales environnementaux.

---

## Table des matières
1. [Étape 1 : Configuration de l'environnement et installation des bibliothèques](#etape-1--configuration-de-lenvironnement-et-installation-des-bibliothèques)
2. [Étape 2 : Collecte des données](#etape-2--collecte-des-données)
3. [Étape 3 : Modèle de classification de sujets](#etape-3--modèle-de-classification-de-sujets)
4. [Étape 4 : Enrichissement NLP des articles](#etape-4--enrichissement-nlp-des-articles)
5. [Étape 5 : Résultats et visualisation](#etape-5--résultats-et-visualisation)
6. [Fichiers du projet](#fichiers-du-projet)
7. [Exécution](#exécution)
8. [Améliorations futures](#améliorations-futures)

---

## Étape 1 : Configuration de l'environnement et installation des bibliothèques

1. Créez un nouvel environnement virtuel pour isoler les dépendances :
  ```bash
  `conda create -n myenv python=3.10`
  `conda activate myenv`


2. Maintenant installer les packages
Packages de base pour l'analyse de données et le machine learning :
- `conda install numpy pandas matplotlib seaborn scikit-learn jupyter` 
Packages pour le NLP :
- `conda install -c conda-forge spacy`
- `conda install -c huggingface transformers`
- `conda install nltk`
Packages pour le web scraping :
- `conda install requests beautifulsoup4`
- `pip install scrapy` (Scrapy via pip car il peut y avoir des problèmes avec la version conda).

Une fois tout installé, il faudra télécharger les modèles de langue
- `python -m spacy download fr_core_news_lg`
- `python -m nltk.downloader punkt vader_lexicon averaged_perceptron_tagger`

3. Enregistrer les dépendance dans un fichier requirements.txt
- `pip freeze > requirements.txt`


## ETAPE 2 : COLLECTE DES DONNEES

Le script scraper_new.pya pour objectif de :

1. Collecteur des articles provenant de flux RSS catégorisés (technologie, sport, affaires, divertissement et politique).
2. Sauvegarder les articles dans une base de données SQLite.
3. Exporter les articles dans des fichiers JSON pour une analyse supplémentaire.

```bash
python scraper_new.py
```

**Fonctionnalités principales :**

- Scraping des flux RSS défini dans le fichier.
- Sauvegarde des articles dans data/articles.dbet fichiers JSON (dossier data).


## ETAPE 3 : MODELE DE CLASSIFICATION DES SUJETS

Le fichier training_models.py s'occupe de la classification des articles en utilisant un modèle Naive Bayes entraîné sur un jeu de données. Voici les étapes principales :

1. Préparation des données :
   - Chargement des données d'entraînement (fichier CSV bbc_news_train.txt).
   - Vectorisation des textes avec CountVectorizer.

2. Entraînement et évaluation du modèle :
   - Division des données en ensembles d'entraînement et de test.
   - Entraînement d'un modèle Naive Bayes multinomial.
   - Tracé des courbes d'apprentissage ( results/learning_curves.png).

3. Sauvegarde :
   - Le modèle et le vecteur sont sauvegardés dans le fichier results/topic_classifier.pkl.

``` bash
python training_models.py
```


## ETAPE 4 : ENRICHISSEMENT NLP DES ARTICLES

Le fichier nlp_enriched_news.py enrichit les articles de la base de données avec les informations suivantes :

1. ***Détection des entités (organisations)*** : Utilisation de ``spaCy`` pour extraire les noms d'organisations dans le texte.

2. ***Classification de sujets*** : Application du modèle de classification entraîné pour déterminer le sujet de l'article.

3. ***Analyse de sentiment*** : (Placeholder pour un module futur.)

4. ***Détection de scandales environnementaux*** : Comparaison des textes aux mots-clés comme "pollution" et "déforestation".

5. ***Prolongement choisi et pourquoi?*** : 
Utilisation des plongements ``en_core_web_lg`` de spaCy, car ce modèle est adapté à l'anglais et propose des vecteurs de haute qualité.

6. ***Similarité choisie et pourquoi?*** : 
 Calcul les similarités cosinus entre le vecteur d'une phrase et chaque mot-clé grâce à ``doc.similarity(keyword_doc)`` car facile à interpréter, bien adapté aux vecteurs denses tels que ceux de spaCy.

**Sortie principale :**
- Base de données mise à jour ( data/articles.db).
- Fichier CSV enrichi ( results/enhanced_news.csv).

``` bash
python nlp_enriched_news.py
```


## ETAPE 5 : RESULTATS ET VISUALISATION

### Visualisation des résultats :
1. Cours d'apprentissage : results/learning_curves.png
2. Fichier enrichi des articles : results/enhanced_news.csv

Les articles avec un score élevé de "scandal_distance" (>= 0.5) sont mis en avant comme des cas problématiques probables.

### Structure du fichier enrichi :
| **Colonne**          | **Description**                                                                 |
|-----------------------|---------------------------------------------------------------------------------|
| **Unique_ID**         | Identifiant unique de l'article (UUID).                                        |
| **URL**               | Lien vers l'article.                                                          |
| **Date_scraped**      | Date de récupération de l'article (ISO format).                                |
| **Headline**          | Titre de l'article.                                                           |
| **Body**              | Corps de l'article.                                                           |
| **Org**               | Liste des organisations détectées (au format JSON).                           |
| **Topics**            | Sujet principal de l'article (prédit par le classificateur).                  |
| **Sentiment**         | Score de sentiment de l'article (placeholder actuellement, valeur = 0.0).     |
| **Scandal_distance**  | Score indiquant la similitude avec les mots-clés de catastrophes environnementales. |
| **Top_10**            | Indique si l'article figure parmi les 10 meilleurs en termes de `Scandal_distance`. |



## FICHIERS DU PROJET

.
├── data/
│   ├── articles.db
│   ├── technology-articles-2025-01-26.json
│   ├── ...
├── results/
│   ├── enhanced_news.csv
│   ├── learning_curves.png
│   ├── topic_classifier.pkl
├── scraper_new.py
├── training_models.py
├── nlp_enriched_news.py
├── requirements.txt
└── README.md


## EXECUTION
(VOIR DANS LES ETAPES PLUS HAUT)

## QUESTION LIEE AU SURAPPRENTISSAGE

- Division en ensembles d'entraînement et de test
X_train, X_test, y_train, y_test = train_test_split(X_vectorized, y, test_size=0.2, random_state=42)

**Explications :**
- test_size=0.2: Cela signifie que 20 % des données sont réservées pour l'ensemble de test, tandis que les 80 % restants servent à l'entraînement.
- random_state=42: Cela garantit que la division des données est reproductible. Si vous relancez le code, vous obtiendrez toujours la même séparation des ensembles d'entraînement et de test.
- Ensembles :
   - X_trainet y_traincontiennent respectivement les caractéristiques et les étiquettes de l'ensemble d'entraînement (80 % des données).
   - X_testet y_testcontiennent respectivement les caractéristiques et les étiquettes de l'ensemble de test (20 % des données).

`Mon code divise correctement les données en deux ensembles pour évaluer les performances sur des données non vues. Cela est conforme aux bonnes pratiques pour éviter le surapprentissage et mesurer la capacité de généralisation du modèle.`

***AUSSI : Les courbes pour les ensembles d'entraînement et de validation convergentes vers des performances similaires***.

### DEFINITION SURAPPENTISSAGE :
Le surapprentissage (ou overfitting ) se produit lorsqu'un modèle apprend trop de détails ou de bruit spécifique aux données d'entraînement, au point qu'il perd sa capacité à généraliser sur de nouvelles données. Cela signifie que le modèle "mémorise" les exemples d'entraînement plutôt que d'apprendre les tendances générales.



## AMELIORATIONS FUTURES

1. **Analyse de sentiment complète** : Ajouter un modèle d'analyse des sentiments basé sur Transformers.

2. **Dashboard interactif** : Intégrer un tableau de bord avec des graphiques interactifs pour visualiser les données.

3. **Scandales spécifiques** : Étendre la détection des scandales à d'autres domaines comme la finance ou la politique.

4. **Internationalisation** : Prise en charge de plusieurs langues pour le scraping et l'analyse PNL


## AUTEUR

Ce projet a été réalisé par ***Nocoulibaly*** . Pour toute question ou suggestion, n'hésitez pas à me contacter😊.