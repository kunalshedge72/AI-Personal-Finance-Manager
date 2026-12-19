
import sqlite3
from pathlib import Path

# Database location
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "personal_finance.db"


# Function 1: Add monthly budget
def add_budget(user_id, category, amount, month):

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO budgets
            (user_id, category, amount, month)
            VALUES (?, ?, ?, ?)
        """, (user_id, category, amount, month))

        connection.commit()
        print("Budget added successfully!")

    except sqlite3.IntegrityError as error:
        print("Database error:", error)

    finally:
        connection.close()


# Function 2: View monthly budgets
def view_budgets(user_id, month):

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT budget_id, category, amount, month
        FROM budgets
        WHERE user_id = ? AND month = ?
    """, (user_id, month))

    records = cursor.fetchall()

    print("\n========== MONTHLY BUDGETS ==========")

    if not records:
        print("No budgets found.")

    for record in records:
        print("Budget ID:", record[0])
        print("Category:", record[1])
        print("Budget Amount: Rs.", record[2])
        print("Month:", record[3])
        print("------------------------------------")

    connection.close()


# Function 3: Calculate total budget
def total_budget(user_id, month):

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT SUM(amount)
        FROM budgets
        WHERE user_id = ? AND month = ?
    """, (user_id, month))

    result = cursor.fetchone()

    total = result[0] if result[0] is not None else 0

    print("\nTotal Monthly Budget: Rs.", total)

    connection.close()


if __name__ == "__main__":

    add_budget(1, "Food", 5000, "2026-12")

    view_budgets(1, "2026-12")

    total_budget(1, "2026-12")
