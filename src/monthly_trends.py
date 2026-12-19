
import sqlite3
import pandas as pd
from pathlib import Path

# Database location
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "personal_finance.db"


def monthly_spending_trends(user_id):

    connection = sqlite3.connect(DB_PATH)

    query = """
        SELECT expense_date, amount
        FROM expenses
        WHERE user_id = ?
    """

    df = pd.read_sql_query(query, connection, params=(user_id,))

    connection.close()

    if df.empty:
        print("No expense records found.")
        return

    # Convert date into datetime format
    df["expense_date"] = pd.to_datetime(
        df["expense_date"], errors="coerce"
    )

    df["amount"] = pd.to_numeric(
        df["amount"], errors="coerce"
    )

    # Remove invalid records
    df = df.dropna(subset=["expense_date", "amount"])

    if df.empty:
        print("No valid expense records found.")
        return

    # Extract month
    df["month"] = df["expense_date"].dt.to_period("M")

    # Calculate monthly expenses
    monthly_data = (
        df.groupby("month")["amount"]
        .sum()
        .reset_index()
    )

    print("\n========== MONTHLY SPENDING TRENDS ==========")

    print(monthly_data.to_string(index=False))


if __name__ == "__main__":

    monthly_spending_trends(1)
