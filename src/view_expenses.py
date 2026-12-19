
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "personal_finance.db"


def view_expenses():

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT expense_id, user_id, amount,
               category, description, expense_date
        FROM expenses
    """)

    expenses = cursor.fetchall()

    print("\n========== EXPENSE RECORDS ==========")

    for expense in expenses:

        print("Expense ID:", expense[0])
        print("User ID:", expense[1])
        print("Amount: ₹", expense[2])
        print("Category:", expense[3])
        print("Description:", expense[4])
        print("Date:", expense[5])
        print("-----------------------------------")

    connection.close()


if __name__ == "__main__":
    view_expenses()
