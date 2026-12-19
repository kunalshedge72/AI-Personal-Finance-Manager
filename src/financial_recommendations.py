
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "personal_finance.db"


def generate_recommendations(user_id, month):

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    # Get monthly income
    cursor.execute("""
        SELECT COALESCE(SUM(amount), 0)
        FROM income
        WHERE user_id = ?
        AND substr(income_date, 1, 7) = ?
    """, (user_id, month))

    total_income = cursor.fetchone()[0]

    # Get monthly expenses
    cursor.execute("""
        SELECT COALESCE(SUM(amount), 0)
        FROM expenses
        WHERE user_id = ?
        AND substr(expense_date, 1, 7) = ?
    """, (user_id, month))

    total_expenses = cursor.fetchone()[0]

    savings = total_income - total_expenses

    print("\n========== FINANCIAL RECOMMENDATIONS ==========")

    print("Month:", month)
    print("Total Income: ₹", total_income)
    print("Total Expenses: ₹", total_expenses)
    print("Savings: ₹", savings)

    print("\n========== RECOMMENDATIONS ==========")

    if total_income == 0:
        print("1. Add your income records to analyse your savings.")
    elif savings < 0:
        print("1. Warning: Your expenses are higher than your income.")
        print("   Review non-essential spending.")
    else:
        savings_rate = (savings / total_income) * 100

        if savings_rate < 20:
            print("1. Your savings rate is below 20%.")
            print("   Try to reduce unnecessary expenses.")
        else:
            print("1. Good! Your savings rate is healthy.")

    # Check category budgets
    cursor.execute("""
        SELECT
            b.category,
            b.amount,
            COALESCE(SUM(e.amount), 0)
        FROM budgets b
        LEFT JOIN expenses e
            ON b.user_id = e.user_id
            AND b.category = e.category
            AND substr(e.expense_date, 1, 7) = b.month
        WHERE b.user_id = ?
        AND b.month = ?
        GROUP BY b.category, b.amount
    """, (user_id, month))

    budgets = cursor.fetchall()

    for category, budget, spent in budgets:

        if spent > budget:
            print(
                f"2. {category}: You exceeded your budget by "
                f"₹{spent - budget:.2f}."
            )

        elif spent >= budget * 0.8:
            print(
                f"2. {category}: You have used over 80% "
                "of your budget. Control spending."
            )

        else:
            print(f"2. {category}: Spending is within budget.")

    if not budgets:
        print("No budgets found for this month.")

    connection.close()


if __name__ == "__main__":
    generate_recommendations(1, "2026-12")
