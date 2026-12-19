
import sqlite3
from pathlib import Path

# Database location
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "personal_finance.db"


def category_expense_analysis(user_id, month):

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            category,
            SUM(amount) AS total_expense
        FROM expenses
        WHERE user_id = ?
        AND strftime('%Y-%m', expense_date) = ?
        GROUP BY category
        ORDER BY total_expense DESC
    """, (user_id, month))

    records = cursor.fetchall()

    print("\n========== CATEGORY-WISE EXPENSE ANALYSIS ==========")

    if not records:
        print("No expenses found for this month.")

    for record in records:

        category = record[0]
        total = record[1]

        print("Category:", category)
        print("Total Spending: Rs.", total)
        print("-----------------------------------")

    connection.close()


if __name__ == "__main__":

    category_expense_analysis(1, "2026-12")
