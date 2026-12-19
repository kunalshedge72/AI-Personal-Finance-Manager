
import sqlite3
import pandas as pd
from pathlib import Path

# Database location
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "personal_finance.db"


def load_expense_data(user_id):

    connection = sqlite3.connect(DB_PATH)

    query = """
        SELECT
            expense_id,
            user_id,
            amount,
            category,
            description,
            expense_date
        FROM expenses
        WHERE user_id = ?
    """

    df = pd.read_sql_query(query, connection, params=(user_id,))

    connection.close()

    return df


if __name__ == "__main__":

    expenses = load_expense_data(1)

    print("\n========== EXPENSE DATA ==========")

    print(expenses)

    print("\n========== DATA INFORMATION ==========")

    print(expenses.info())

    print("\n========== FIRST FIVE RECORDS ==========")

    print(expenses.head())
