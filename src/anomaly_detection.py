
import sqlite3
import pandas as pd
from pathlib import Path
from sklearn.ensemble import IsolationForest

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "personal_finance.db"


def detect_anomalies(user_id):

    connection = sqlite3.connect(DB_PATH)

    query = """
        SELECT
            expense_id,
            amount,
            category,
            description,
            expense_date
        FROM expenses
        WHERE user_id = ?
    """

    df = pd.read_sql_query(
        query,
        connection,
        params=(user_id,)
    )

    connection.close()

    if len(df) < 10:
        print("At least 10 expense records are required.")
        return

    # Prepare data for machine learning
    df["amount"] = pd.to_numeric(
        df["amount"],
        errors="coerce"
    )

    df = df.dropna(subset=["amount", "category"])

    if len(df) < 10:
        print("Not enough valid expense records.")
        return

    # Convert categories into numerical columns
    category_data = pd.get_dummies(
        df["category"],
        dtype=int
    )

    X = pd.concat(
        [df[["amount"]], category_data],
        axis=1
    )

    # Train Isolation Forest
    model = IsolationForest(
        contamination=0.1,
        random_state=42
    )

    df["anomaly"] = model.fit_predict(X)

    print("\n========== EXPENSE ANOMALY DETECTION ==========")

    anomalies = df[df["anomaly"] == -1]

    if anomalies.empty:
        print("No unusual expenses detected.")
    else:
        print("\nUnusual Expenses Found:\n")

        print(
            anomalies[
                [
                    "expense_id",
                    "amount",
                    "category",
                    "description",
                    "expense_date"
                ]
            ].to_string(index=False)
        )

    print("\nTotal Expenses:", len(df))
    print("Unusual Expenses:", len(anomalies))
    print("Normal Expenses:", len(df) - len(anomalies))


if __name__ == "__main__":
    detect_anomalies(1)
