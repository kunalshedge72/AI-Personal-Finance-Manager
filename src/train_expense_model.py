
import pandas as pd
import joblib

from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
from sklearn.metrics import accuracy_score, classification_report


# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent

DATA_PATH = BASE_DIR / "data" / "expense_ml_dataset.csv"

MODEL_DIR = BASE_DIR / "models"

MODEL_DIR.mkdir(exist_ok=True)


def train_model():

    # Load dataset
    df = pd.read_csv(DATA_PATH)

    # Select required columns
    df = df.dropna(subset=["description", "category"])

    X = df["description"].astype(str)
    y = df["category"].astype(str)

    # Check dataset
    print("\nDataset shape:", df.shape)
    print("\nCategory distribution:")
    print(y.value_counts())

    # Check minimum examples
    if y.value_counts().min() < 2:
        print("Need at least 2 examples per category.")
        return

    # Split training and testing data
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.2,
        random_state=42,
        stratify=y
    )

    # Create ML pipeline
    model = Pipeline([
        ("tfidf", TfidfVectorizer()),
        ("classifier", MultinomialNB())
    ])

    # Train model
    model.fit(X_train, y_train)

    # Make predictions
    predictions = model.predict(X_test)

    # Evaluate model
    accuracy = accuracy_score(y_test, predictions)

    print("\n========== MODEL EVALUATION ==========")

    print("Accuracy:", round(accuracy * 100, 2), "%")

    print("\nClassification Report:")

    print(classification_report(
        y_test,
        predictions,
        zero_division=0
    ))

    # Save trained model
    model_path = MODEL_DIR / "expense_category_model.joblib"

    joblib.dump(model, model_path)

    print("\nModel saved successfully!")
    print("Location:", model_path)


if __name__ == "__main__":

    train_model()
