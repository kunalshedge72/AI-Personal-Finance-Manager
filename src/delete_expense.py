
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "personal_finance.db"


def delete_expense(expense_id):

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM expenses
        WHERE expense_id = ?
    """, (expense_id,))

    connection.commit()

    if cursor.rowcount > 0:
        print("Expense deleted successfully!")
    else:
        print("Expense ID not found.")

    connection.close()


if __name__ == "__main__":
    delete_expense(1)
