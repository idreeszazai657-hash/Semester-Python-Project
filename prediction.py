
from pathlib import Path
import sys
import joblib


if getattr(sys, "frozen", False):
    PROJECT_ROOT = Path(sys._MEIPASS)
else:
    PROJECT_ROOT = Path(__file__).resolve().parents[2]


MODEL_FILE = PROJECT_ROOT / "models" / "fake_news_model.joblib"


def load_model():
    if not MODEL_FILE.exists():
        raise FileNotFoundError(
            f"Trained model not found at: {MODEL_FILE}"
        )

    return joblib.load(MODEL_FILE)


def predict_news(article_text):
    if not isinstance(article_text, str) or not article_text.strip():
        raise ValueError("Please enter news article text.")

    model = load_model()

    prediction = model.predict([article_text])[0]
    probabilities = model.predict_proba([article_text])[0]

    confidence = float(max(probabilities) * 100)

    result = "Fake News" if prediction == 0 else "Real News"

    if confidence >= 75:
        level = "Higher model confidence"
    elif confidence >= 60:
        level = "Moderate model confidence"
    else:
        level = "Low model confidence"

    return {
        "prediction": result,
        "confidence": round(confidence, 2),
        "confidence_level": level,
        "warning": (
            "This is a machine-learning prediction, "
            "not verified fact-checking."
        )
    }
