
import sqlite3
from pathlib import Path

# Database location
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "personal_finance.db"


def analyze_budget(user_id, month):

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT
            b.category,
            b.amount,
            COALESCE(SUM(e.amount), 0) AS actual_expense
        FROM budgets b

        LEFT JOIN expenses e
            ON b.user_id = e.user_id
            AND b.category = e.category
            AND strftime('%Y-%m', e.expense_date) = b.month

        WHERE b.user_id = ?
        AND b.month = ?

        GROUP BY b.budget_id, b.category, b.amount
    """, (user_id, month))

    records = cursor.fetchall()

    print("\n========== BUDGET ANALYSIS ==========")

    if not records:
        print("No budget records found for this month.")

    for record in records:

        category = record[0]
        budget = record[1]
        actual = record[2]

        remaining = budget - actual

        if actual > budget:
            status = "OVER BUDGET"
        else:
            status = "WITHIN BUDGET"

        print("\nCategory:", category)
        print("Budget: Rs.", budget)
        print("Actual Expense: Rs.", actual)
        print("Remaining: Rs.", remaining)
        print("Status:", status)
        print("-----------------------------------")

    connection.close()


if __name__ == "__main__":

    analyze_budget(1, "2026-12")
