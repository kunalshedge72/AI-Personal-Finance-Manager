
import sqlite3
from pathlib import Path

# Database location
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "personal_finance.db"


def add_expense(user_id, amount, category, description, expense_date):

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO expenses
            (user_id, amount, category, description, expense_date)
            VALUES (?, ?, ?, ?, ?)
        """, (user_id, amount, category, description, expense_date))

        connection.commit()

        print("Expense added successfully!")

    except sqlite3.IntegrityError as error:
        print("Database error:", error)

    finally:
        connection.close()


# Add sample expense
if __name__ == "__main__":
    add_expense(
        1,
        150,
        "Food",
        "Lunch",
        "2026-12-18"
    )
