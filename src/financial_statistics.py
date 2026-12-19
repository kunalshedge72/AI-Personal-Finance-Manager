
import sqlite3
import pandas as pd
import numpy as np
from pathlib import Path

# Database location
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "personal_finance.db"


def financial_statistics(user_id):

    connection = sqlite3.connect(DB_PATH)

    query = """
        SELECT amount
        FROM expenses
        WHERE user_id = ?
    """

    df = pd.read_sql_query(query, connection, params=(user_id,))

    connection.close()

    if df.empty:
        print("No expense records found.")
        return

    # Convert expenses into NumPy array
    amounts = pd.to_numeric(df["amount"], errors="coerce").dropna().to_numpy()

    if amounts.size == 0:
        print("No valid expense amounts found.")
        return

    # Calculate statistics
    total = np.sum(amounts)
    average = np.mean(amounts)
    maximum = np.max(amounts)
    minimum = np.min(amounts)
    standard_deviation = np.std(amounts)

    # Display results
    print("\n========== FINANCIAL STATISTICS ==========")

    print("Total Expense: Rs.", round(total, 2))
    print("Average Expense: Rs.", round(average, 2))
    print("Maximum Expense: Rs.", round(maximum, 2))
    print("Minimum Expense: Rs.", round(minimum, 2))
    print("Standard Deviation: Rs.", round(standard_deviation, 2))


if __name__ == "__main__":

    financial_statistics(1)
