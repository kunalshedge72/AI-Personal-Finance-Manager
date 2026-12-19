
import sqlite3
import pandas as pd
from pathlib import Path
from sklearn.linear_model import LinearRegression

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "personal_finance.db"


def predict_future_expenses(user_id):

    connection = sqlite3.connect(DB_PATH)

    query = """
        SELECT
            substr(expense_date, 1, 7) AS month,
            SUM(amount) AS total_expenses
        FROM expenses
        WHERE user_id = ?
        GROUP BY substr(expense_date, 1, 7)
        ORDER BY month
    """

    df = pd.read_sql_query(
        query,
        connection,
        params=(user_id,)
    )

    connection.close()

    print("\n========== MONTHLY EXPENSE DATA ==========")
    print(df.to_string(index=False))

    if len(df) < 3:
        print("\nNot enough monthly data for prediction.")
        print("Please add expenses for at least 3 different months.")
        return

    # Convert months into numerical values
    df["month_number"] = range(1, len(df) + 1)

    X = df[["month_number"]]
    y = df["total_expenses"]

    # Train Linear Regression model
    model = LinearRegression()
    model.fit(X, y)

    # Predict next month
    next_month = len(df) + 1

    prediction = model.predict([[next_month]])

    print("\n========== FUTURE EXPENSE PREDICTION ==========")
    print(
        "Predicted next month expenses: ₹",
        round(prediction[0], 2)
    )


if __name__ == "__main__":
    predict_future_expenses(1)
