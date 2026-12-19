
import sqlite3
from pathlib import Path

# Database location
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "personal_finance.db"


# Function to delete budget
def delete_budget(budget_id, user_id):

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM budgets
        WHERE budget_id = ? AND user_id = ?
    """, (budget_id, user_id))

    connection.commit()

    if cursor.rowcount > 0:
        print("Budget deleted successfully!")
    else:
        print("Budget record not found.")

    connection.close()


if __name__ == "__main__":

    print("Budget deletion module is ready.")
