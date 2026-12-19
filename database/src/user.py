
import sqlite3


def add_user(name, email):

    connection = sqlite3.connect(
        "database/personal_finance.db"
    )

    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO users (name, email)
        VALUES (?, ?)
    """, (name, email))

    connection.commit()

    print("User added successfully!")

    connection.close()


add_user("Kunal", "kunal@example.com")
