
import sqlite3
from pathlib import Path

# Database location
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "personal_finance.db"


def transaction_history(user_id):

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            income_date AS transaction_date,
            'INCOME' AS transaction_type,
            source AS description,
            amount
        FROM income
        WHERE user_id = ?

        UNION ALL

        SELECT
            expense_date AS transaction_date,
            'EXPENSE' AS transaction_type,
            category AS description,
            amount
        FROM expenses
        WHERE user_id = ?

        ORDER BY transaction_date DESC
    """, (user_id, user_id))

    records = cursor.fetchall()

    print("\n========== TRANSACTION HISTORY ==========")

    if not records:
        print("No transactions found.")

    for record in records:

        print("Date:", record[0])
        print("Type:", record[1])
        print("Description:", record[2])
        print("Amount: Rs.", record[3])
        print("-----------------------------------")

    connection.close()


if __name__ == "__main__":

    transaction_history(1)
