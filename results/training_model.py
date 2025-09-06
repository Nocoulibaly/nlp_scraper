import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.model_selection import train_test_split, learning_curve
from sklearn.naive_bayes import MultinomialNB
import matplotlib.pyplot as plt
import pickle
import os
import numpy as np

# Dossier pour sauvegarder les résultats
RESULTS_DIR = "results"
os.makedirs(RESULTS_DIR, exist_ok=True)

# Charger les données d'entraînement
training_data_path = "data/bbc_news_train.txt"  # Assurez-vous d'avoir ce fichier
training_data = pd.read_csv(training_data_path)

# Préparation des données
X = training_data['Text']  # Colonne contenant les textes
y = training_data['Category']  # Colonne contenant les étiquettes

# Vectorisation
vectorizer = CountVectorizer(stop_words='english')
X_vectorized = vectorizer.fit_transform(X)

# Division en ensembles d'entraînement et de test
X_train, X_test, y_train, y_test = train_test_split(X_vectorized, y, test_size=0.2, random_state=42)

# Entraînement du modèle
model = MultinomialNB()
model.fit(X_train, y_train)

# Évaluation
train_accuracy = model.score(X_train, y_train)
test_accuracy = model.score(X_test, y_test)

# Tracer les courbes d'apprentissage
train_sizes, train_scores, test_scores = learning_curve(
    model, X_vectorized, y, cv=5, train_sizes=np.linspace(0.1, 1.0, 5), random_state=42
)

train_scores_mean = np.mean(train_scores, axis=1)
test_scores_mean = np.mean(test_scores, axis=1)

plt.figure(figsize=(10, 6))
plt.plot(train_sizes, train_scores_mean, 'o-', label="Training score")
plt.plot(train_sizes, test_scores_mean, 'o-', label="Validation score")
plt.title("Learning Curves")
plt.xlabel("Training Set Size")
plt.ylabel("Accuracy")
plt.legend(loc="best")
plt.grid()
plt.savefig(os.path.join(RESULTS_DIR, "learning_curves.png"))
print(f"Learning curves saved to {os.path.join(RESULTS_DIR, 'learning_curves.png')}")

# Affichage des scores
print(f"Train Accuracy: {train_accuracy * 100:.2f}%")
print(f"Test Accuracy: {test_accuracy * 100:.2f}%")

# Sauvegarde du modèle et du vecteur
model_path = os.path.join(RESULTS_DIR, "topic_classifier.pkl")
with open(model_path, "wb") as f:
    pickle.dump((model, vectorizer), f)

print(f"Model and vectorizer saved to {model_path}")
