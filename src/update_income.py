
import sqlite3
from pathlib import Path

# Database location
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "personal_finance.db"


# Function to update income
def update_income(income_id, user_id, new_amount, new_source, new_date):

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    cursor.execute("""
        UPDATE income
        SET amount = ?,
            source = ?,
            income_date = ?
        WHERE income_id = ? AND user_id = ?
    """, (new_amount, new_source, new_date, income_id, user_id))

    connection.commit()

    if cursor.rowcount > 0:
        print("Income updated successfully!")
    else:
        print("Income record not found.")

    connection.close()


if __name__ == "__main__":

    print("Income update module is ready.")