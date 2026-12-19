
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "personal_finance.db"


def add_sample_expenses():

    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()

    sample_data = [

        # FOOD - 6 records
        (1, 150, "Food", "Lunch at restaurant", "2026-12-10"),
        (1, 250, "Food", "Dinner at hotel", "2026-12-11"),
        (1, 400, "Food", "Grocery shopping", "2026-12-16"),
        (1, 180, "Food", "Breakfast", "2026-12-19"),
        (1, 120, "Food", "Pizza order", "2026-12-20"),
        (1, 450, "Food", "Restaurant lunch", "2026-12-21"),

        # SHOPPING - 5 records
        (1, 500, "Shopping", "Clothes shopping", "2026-12-12"),
        (1, 1000, "Shopping", "Shopping mall purchase", "2026-12-15"),
        (1, 700, "Shopping", "Shoes purchase", "2026-12-22"),
        (1, 900, "Shopping", "Clothing purchase", "2026-12-23"),
        (1, 350, "Shopping", "Online shopping", "2026-12-24"),

        # TRAVEL - 5 records
        (1, 300, "Travel", "Petrol expense", "2026-12-13"),
        (1, 600, "Travel", "Cab booking", "2026-12-17"),
        (1, 250, "Travel", "Bus ticket", "2026-12-25"),
        (1, 500, "Travel", "Taxi fare", "2026-12-26"),
        (1, 800, "Travel", "Train ticket", "2026-12-27"),

        # ENTERTAINMENT - 5 records
        (1, 200, "Entertainment", "Movie ticket", "2026-12-14"),
        (1, 300, "Entertainment", "Cinema ticket", "2026-12-28"),
        (1, 450, "Entertainment", "Gaming subscription", "2026-12-29"),
        (1, 200, "Entertainment", "Concert ticket", "2026-12-30"),
        (1, 350, "Entertainment", "Music subscription", "2026-12-31"),

        # BILLS - 5 records
        (1, 350, "Bills", "Electricity bill", "2026-12-18"),
        (1, 600, "Bills", "Internet bill", "2026-12-20"),
        (1, 900, "Bills", "Mobile bill payment", "2026-12-21"),
        (1, 1200, "Bills", "Water bill", "2026-12-22"),
        (1, 1500, "Bills", "Monthly electricity payment", "2026-12-23")
    ]

    try:
        added = 0

        for record in sample_data:

            cursor.execute("""
                SELECT 1 FROM expenses
                WHERE user_id = ?
                AND amount = ?
                AND category = ?
                AND description = ?
                AND expense_date = ?
            """, record)

            if cursor.fetchone() is None:

                cursor.execute("""
                    INSERT INTO expenses
                    (user_id, amount, category, description, expense_date)
                    VALUES (?, ?, ?, ?, ?)
                """, record)

                added += 1

        connection.commit()

        print("\nSample expense insertion completed!")
        print("New records added:", added)
        print("Expected sample records: 26")

        cursor.execute("""
            SELECT category, COUNT(*)
            FROM expenses
            WHERE user_id = 1
            GROUP BY category
            ORDER BY category
        """)

        print("\n========== CATEGORY DISTRIBUTION ==========")

        for category, count in cursor.fetchall():
            print(category, ":", count)

        cursor.execute("""
            SELECT COUNT(*)
            FROM expenses
            WHERE user_id = 1
        """)

        print("\nTotal user expenses:", cursor.fetchone()[0])

    finally:
        connection.close()


if __name__ == "__main__":
    add_sample_expenses()
