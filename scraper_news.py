import requests
from bs4 import BeautifulSoup
import os
import uuid
import sqlite3
import json
from datetime import datetime

# Liste des flux RSS par catégorie
RSS_FEEDS = {
    "technologie": "https://news.google.com/rss/search?q=technology",
    "sport": "https://news.google.com/rss/search?q=sports",
    "affaires": "https://news.google.com/rss/search?q=business",
    "divertissement": "https://news.google.com/rss/search?q=entertainment",
    "politique": "https://news.google.com/rss/search?q=Politics",
}

# Dossier pour les fichiers JSON
DATA_PATH = "data"
os.makedirs(DATA_PATH, exist_ok=True)

# Base de données SQLite
DB_FILE = "data/articles.db"

def initialize_database():
    """Créer la base de données et la table si elle n'existe pas."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS articles (
            id TEXT PRIMARY KEY,
            category TEXT,
            url TEXT,
            title TEXT,
            body TEXT,
            date TEXT
        )
    """)
    conn.commit()
    conn.close()

def store_article(article_data):
    """Enregistrer un article dans la base de données."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO articles (id, category, url, title, body, date)
            VALUES (:id, :category, :url, :title, :body, :date)
        """, article_data)
        conn.commit()
    except sqlite3.IntegrityError:
        # Ignore les doublons (id unique déjà dans la base)
        pass
    conn.close()

def scrape_articles(category, rss_feed, num_articles=300):
    """Extraire des articles d'un flux RSS et les enregistrer."""
    response = requests.get(rss_feed)
    soup = BeautifulSoup(response.content, 'xml')

    articles_elements = soup.find_all('item')
    articles = []
    
    for article in articles_elements[:num_articles]:
        title = article.find('title').text.strip() if article.find('title') else "Titre inconnu"
        link = article.find('link').text.strip() if article.find('link') else "Lien inconnu"
        body = article.find('description').text.strip() if article.find('description') else "Pas de description"
        date = article.find('pubDate').text.strip() if article.find('pubDate') else datetime.now().isoformat()

        article_data = {
            "id": str(uuid.uuid4()),
            "category": category,
            "url": link,
            "title": title,
            "body": body,
            "date": date,
        }
        articles.append(article_data)

        # Sauvegarder l'article dans la base de données
        store_article(article_data)
    
    return articles

def save_to_json(articles, category, filename):
    """Sauvegarder les articles dans un fichier JSON."""
    filepath = os.path.join(DATA_PATH, filename)
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(articles, f, indent=4, ensure_ascii=False)
    print(f"Saved {len(articles)} articles for category '{category}' to {filepath}.")

def main():
    initialize_database()
    total_articles = 0

    for category, rss_feed in RSS_FEEDS.items():
        articles = scrape_articles(category, rss_feed)
        total_articles += len(articles)

        # Sauvegarde dans un fichier JSON par catégorie
        today = datetime.now().strftime('%Y-%m-%d')
        save_to_json(articles, category, f'{category}-articles-{today}.json')

    print(f"Total articles scraped and saved: {total_articles}")

if __name__ == "__main__":
    main()
