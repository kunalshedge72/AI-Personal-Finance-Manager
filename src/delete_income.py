
import sqlite3
from pathlib import Path

# Database location
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "personal_finance.db"


# Function to delete income
def delete_income(income_id, user_id):

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        DELETE FROM income
        WHERE income_id = ? AND user_id = ?
    """, (income_id, user_id))

    connection.commit()

    if cursor.rowcount > 0:
        print("Income deleted successfully!")
    else:
        print("Income record not found.")

    connection.close()


if __name__ == "__main__":

    print("Income deletion module is ready.")
