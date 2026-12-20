
from pathlib import Path

import joblib
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline


# Project folder
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Input and output files
DATA_FILE = PROJECT_ROOT / "data" / "processed" / "news_dataset.csv"
MODEL_FOLDER = PROJECT_ROOT / "models"
MODEL_FILE = MODEL_FOLDER / "fake_news_model.joblib"


def load_training_data():
    """Load and validate the cleaned news dataset."""

    if not DATA_FILE.exists():
        raise FileNotFoundError(
            "Cleaned dataset not found. Run data_preprocessing.py first."
        )

    data = pd.read_csv(DATA_FILE)

    required_columns = ["content", "label"]

    for column in required_columns:
        if column not in data.columns:
            raise ValueError(f"Missing required column: {column}")

    data = data.dropna(subset=["content", "label"])
    data["content"] = data["content"].astype(str)

    if data.empty:
        raise ValueError("The training dataset is empty.")

    return data


def create_model():
    """Create the TF-IDF and Logistic Regression pipeline."""

    model = Pipeline([
        (
            "tfidf",
            TfidfVectorizer(
                max_features=50000,
                ngram_range=(1, 2),
                min_df=2,
                max_df=0.95,
                sublinear_tf=True,
                stop_words="english"
            )
        ),
        (
            "classifier",
            LogisticRegression(
                max_iter=1000,
                random_state=42
            )
        )
    ])

    return model


def train_and_evaluate():
    """Train the model, evaluate its performance and save it."""

    print("Loading training dataset...")
    data = load_training_data()

    X = data["content"]
    y = data["label"]

    print(f"Total articles: {len(data)}")

    # Divide data into training and testing sets
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42,
        stratify=y
    )

    print(f"Training articles: {len(X_train)}")
    print(f"Testing articles: {len(X_test)}")

    # Create and train model
    print("\nCreating machine-learning model...")
    model = create_model()

    print("Training model. Please wait...")
    model.fit(X_train, y_train)

    # Make predictions on unseen test articles
    print("\nEvaluating model...")
    predictions = model.predict(X_test)

    accuracy = accuracy_score(y_test, predictions)

    print("\n========== MODEL RESULTS ==========")
    print(f"Accuracy: {accuracy * 100:.2f}%")

    print("\nClassification Report:")
    print(
        classification_report(
            y_test,
            predictions,
            target_names=["Fake News", "Real News"],
            zero_division=0
        )
    )

    print("Confusion Matrix:")
    print(confusion_matrix(y_test, predictions))

    # Save trained model
    MODEL_FOLDER.mkdir(parents=True, exist_ok=True)

    joblib.dump(model, MODEL_FILE)

    print("\nModel training completed!")
    print(f"Model saved at: {MODEL_FILE}")


if __name__ == "__main__":
    try:
        train_and_evaluate()
    except (FileNotFoundError, ValueError, OSError) as error:
        print(f"Training error: {error}")
