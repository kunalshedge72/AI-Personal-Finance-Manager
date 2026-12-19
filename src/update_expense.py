
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "personal_finance.db"


def update_expense(expense_id, new_amount):

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE expenses
        SET amount = ?
        WHERE expense_id = ?
    """, (new_amount, expense_id))

    connection.commit()

    if cursor.rowcount > 0:
        print("Expense updated successfully!")
    else:
        print("Expense ID not found.")

    connection.close()


if __name__ == "__main__":
    update_expense(1, 200)
