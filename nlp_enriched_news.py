import sqlite3
import pandas as pd
import spacy
import pickle
import json
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from nltk.corpus import stopwords
from nltk.stem import PorterStemmer
import nltk
from datetime import datetime
import uuid
from pathlib import Path
from nltk.sentiment import SentimentIntensityAnalyzer

# Configurations
DB_FILE = "data/articles.db"
RESULTS_DIR = "results"
nltk.download('stopwords')
STOPWORDS = set(stopwords.words('english'))
STEMMER = PorterStemmer()
# Changer pour le modèle large
nlp = spacy.load("en_core_web_lg")

# Prétraitement des textes
def preprocess_text(text):
    text = text.lower()
    text = ''.join(c for c in text if c.isalnum() or c.isspace())  # Supprime la ponctuation
    words = [word for word in text.split() if word not in STOPWORDS]  # Supprime les mots vides
    return ' '.join(STEMMER.stem(word) for word in words)  # Stemming

# Détection des entités (Organisations)
def detect_entities(text):
    doc = nlp(text)
    return [ent.text for ent in doc.ents if ent.label_ == "ORG"]

# Détection des scandales environnementaux
def detect_scandal(text, keywords):
    doc = nlp(text)
    keyword_docs = [nlp(keyword) for keyword in keywords]
    max_similarity = max([doc.similarity(keyword_doc) for keyword_doc in keyword_docs])
    return max_similarity

def load_articles():
    """Charger les articles depuis la base de données."""
    conn = sqlite3.connect(DB_FILE)
    query = "SELECT * FROM articles"
    articles = pd.read_sql_query(query, conn)
    conn.close()
    return articles

def update_article_with_nlp(article_id, orgs, topic, sentiment, scandal_score):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    # Vérifier si les colonnes existent
    cursor.execute("PRAGMA table_info(articles)")
    columns = [info[1] for info in cursor.fetchall()]
    
    # Ajouter les colonnes manquantes
    if 'orgs' not in columns:
        cursor.execute("ALTER TABLE articles ADD COLUMN orgs TEXT")
    if 'topic' not in columns:
        cursor.execute("ALTER TABLE articles ADD COLUMN topic TEXT")
    if 'sentiment' not in columns:
        cursor.execute("ALTER TABLE articles ADD COLUMN sentiment REAL")
    if 'scandal_score' not in columns:
        cursor.execute("ALTER TABLE articles ADD COLUMN scandal_score REAL")

    # Mettre à jour les données enrichies
    cursor.execute("""
        UPDATE articles
        SET orgs = ?, topic = ?, sentiment = ?, scandal_score = ?
        WHERE id = ?
    """, (json.dumps(orgs), topic, sentiment, scandal_score, article_id))

    conn.commit()
    conn.close()

# Charger le modèle de détection de sujets
model_path = f"{RESULTS_DIR}/topic_classifier.pkl"
with open(model_path, "rb") as f:
    model, vectorizer = pickle.load(f)

def create_enhanced_dataframe(articles, enriched_data):
    """
    Crée un DataFrame enrichi avec la structure demandée
    """
    enhanced_df = pd.DataFrame({
        'Unique_ID': articles['id'],
        'URL': articles['url'],
        'Date_scraped': articles['date'],
        'Headline': articles['title'],
        'Body': articles['body'],
        'Org': [enriched_data[id]['orgs'] for id in articles['id']],
        'Topics': [enriched_data[id]['topic'] for id in articles['id']],
        'Sentiment': [enriched_data[id]['sentiment'] for id in articles['id']],
        'Scandal_distance': [enriched_data[id]['scandal_score'] for id in articles['id']]
    })
    
    # Calculer le Top 10 basé sur le scandal_score
    enhanced_df['Top_10'] = enhanced_df['Scandal_distance'].rank(ascending=False) <= 10
    
    return enhanced_df

# Étapes principales
def main():
    try:
        # Charger les articles
        articles = load_articles()
        keywords = ["pollution", "deforestation", "environmental disaster"]
        total_articles = len(articles)
        
        # Dictionnaire pour stocker les données enrichies
        enriched_data = {}

        print(f"Starting processing of {total_articles} articles\n")

        for index, row in articles.iterrows():
            try:
                article_id = row['id']
                print(f"\nEnriching article {article_id} ({index + 1}/{total_articles}):\n")

                # Initialiser les données enrichies pour cet article
                enriched_data[article_id] = {
                    'orgs': [],
                    'topic': '',
                    'sentiment': 0.0,
                    'scandal_score': 0.0
                }

                print("---------- Cleaning document ----------")
                cleaned_body = preprocess_text(str(row['body']))
                print("Document cleaned successfully")

                print("\n---------- Detect entities ----------")
                try:
                    orgs = detect_entities(cleaned_body)
                    enriched_data[article_id]['orgs'] = orgs
                    if orgs:
                        print(f"Detected {len(orgs)} companies: {', '.join(orgs)}")
                    else:
                        print("No organizations detected")
                except Exception as e:
                    print(f"Error in entity detection: {str(e)}")

                print("\n---------- Topic detection ----------")
                print("Text preprocessing ...")
                try:
                    X_cleaned = vectorizer.transform([cleaned_body])
                    topic = model.predict(X_cleaned)[0]
                    enriched_data[article_id]['topic'] = topic
                    print(f"The topic of the article is: {topic}")
                except Exception as e:
                    print(f"Error in topic detection: {str(e)}")

                print("\n---------- Sentiment analysis ----------")
                print("Text preprocessing ...")
                sia = SentimentIntensityAnalyzer()
                sentiment_scores = sia.polarity_scores(cleaned_body)
                sentiment = sentiment_scores['compound']  # Score de sentiment global (-1 à 1)
                enriched_data[article_id]['sentiment'] = sentiment
                sentiment_label = "neutral" if sentiment == 0 else "positive" if sentiment > 0 else "negative"
                print(f"The article has a {sentiment_label} sentiment ({sentiment:.2f})")

                print("\n---------- Scandal detection ----------")
                print("Computing embeddings and distance ...")
                try:
                    scandal_score = detect_scandal(cleaned_body, keywords)
                    enriched_data[article_id]['scandal_score'] = scandal_score
                    if scandal_score > 0.5:
                        print(f"Environmental scandal detected (score: {scandal_score:.2f})")
                    else:
                        print(f"No environmental scandal detected (score: {scandal_score:.2f})")
                except Exception as e:
                    print(f"Error in scandal detection: {str(e)}")

                # Mettre à jour la base de données
                try:
                    update_article_with_nlp(
                        article_id,
                        enriched_data[article_id]['orgs'],
                        enriched_data[article_id]['topic'],
                        enriched_data[article_id]['sentiment'],
                        enriched_data[article_id]['scandal_score']
                    )
                    print("\nSuccessfully updated database")
                except Exception as e:
                    print(f"\nError updating database: {str(e)}")

                print("\n----------------------------------------")

            except Exception as e:
                print(f"\nError processing article {row['id']}: {str(e)}")
                continue

        # Créer le DataFrame enrichi
        enhanced_df = create_enhanced_dataframe(articles, enriched_data)
        
        # Sauvegarder en CSV
        output_path = Path("results/enhanced_news.csv")
        enhanced_df.to_csv(output_path, index=False)
        print(f"\nEnhanced news saved to {output_path}")

        print("\nNLP enrichment completed and saved in database.")
        
    except Exception as e:
        print(f"\nCritical error in main execution: {str(e)}")
    finally:
        print("\nExecution completed")

if __name__ == "__main__":
    main()