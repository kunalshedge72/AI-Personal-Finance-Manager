
import sqlite3
from pathlib import Path

# Database location
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "personal_finance.db"


# Function 1: Add income
def add_income(user_id, amount, source, income_date):

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO income
            (user_id, amount, source, income_date)
            VALUES (?, ?, ?, ?)
        """, (user_id, amount, source, income_date))

        connection.commit()
        print("Income added successfully!")

    except sqlite3.IntegrityError as error:
        print("Database error:", error)

    finally:
        connection.close()


# Function 2: View income
def view_income(user_id):

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT income_id, amount, source, income_date
        FROM income
        WHERE user_id = ?
    """, (user_id,))

    records = cursor.fetchall()

    print("\n========== INCOME HISTORY ==========")

    if not records:
        print("No income records found.")

    for record in records:
        print("Income ID:", record[0])
        print("Amount: Rs.", record[1])
        print("Source:", record[2])
        print("Date:", record[3])
        print("-----------------------------------")

    connection.close()


# Function 3: Calculate total income
def total_income(user_id):

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT SUM(amount)
        FROM income
        WHERE user_id = ?
    """, (user_id,))

    result = cursor.fetchone()

    total = result[0] if result[0] is not None else 0

    print("\nTotal Income: Rs.", total)

    connection.close()


# Main program
if __name__ == "__main__":

    add_income(1, 30000, "Salary", "2026-12-19")

    view_income(1)

    total_income(1)
