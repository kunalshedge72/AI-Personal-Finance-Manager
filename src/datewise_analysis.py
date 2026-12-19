
import sqlite3
from pathlib import Path

# Database location
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "personal_finance.db"


def datewise_expense_analysis(user_id, month):

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            expense_date,
            SUM(amount) AS daily_expense
        FROM expenses
        WHERE user_id = ?
        AND strftime('%Y-%m', expense_date) = ?
        GROUP BY expense_date
        ORDER BY expense_date ASC
    """, (user_id, month))

    records = cursor.fetchall()

    print("\n========== DATE-WISE EXPENSE ANALYSIS ==========")

    if not records:
        print("No expenses found for this month.")

    for record in records:

        date = record[0]
        total = record[1]

        print("Date:", date)
        print("Total Expense: Rs.", total)
        print("-----------------------------------")

    connection.close()


if __name__ == "__main__":

    datewise_expense_analysis(1, "2026-12")
