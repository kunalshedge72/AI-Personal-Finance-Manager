
import joblib
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

MODEL_PATH = BASE_DIR / "models" / "expense_category_model.joblib"


def predict_expense(description):

    model = joblib.load(MODEL_PATH)

    # Predict category
    prediction = model.predict([description])

    # Calculate prediction probabilities
    probabilities = model.predict_proba([description])

    # Get highest probability
    confidence = max(probabilities[0]) * 100

    print("\n========== AI EXPENSE PREDICTION ==========")

    print("Description:", description)

    print("Predicted Category:", prediction[0])

    print("Prediction Confidence:", round(confidence, 2), "%")

    print("\n========== ALL CATEGORY PROBABILITIES ==========")

    for category, probability in zip(
        model.classes_,
        probabilities[0]
    ):
        print(category, ":", round(probability * 100, 2), "%")


if __name__ == "__main__":

    description = input("Enter expense description: ")

    if not description.strip():
        print("Please enter a valid description.")

    elif MODEL_PATH.exists():
        predict_expense(description)

    else:
        print("Model not found. Train the model first.")
