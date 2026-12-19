
import sqlite3
from pathlib import Path

# Database location
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "personal_finance.db"


def monthly_summary(user_id, month):

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    # Calculate total income
    cursor.execute("""
        SELECT COALESCE(SUM(amount), 0)
        FROM income
        WHERE user_id = ?
        AND strftime('%Y-%m', income_date) = ?
    """, (user_id, month))

    total_income = cursor.fetchone()[0]

    # Calculate total expenses
    cursor.execute("""
        SELECT COALESCE(SUM(amount), 0)
        FROM expenses
        WHERE user_id = ?
        AND strftime('%Y-%m', expense_date) = ?
    """, (user_id, month))

    total_expenses = cursor.fetchone()[0]

    # Calculate savings
    savings = total_income - total_expenses

    # Calculate savings percentage
    if total_income > 0:
        savings_rate = (savings / total_income) * 100
    else:
        savings_rate = 0

    # Display summary
    print("\n========== MONTHLY FINANCIAL SUMMARY ==========")

    print("Month:", month)
    print("Total Income: Rs.", total_income)
    print("Total Expenses: Rs.", total_expenses)
    print("Monthly Savings: Rs.", savings)
    print("Savings Rate:", round(savings_rate, 2), "%")

    connection.close()


if __name__ == "__main__":

    monthly_summary(1, "2026-12")