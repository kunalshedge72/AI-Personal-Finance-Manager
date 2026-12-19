
import sqlite3


def add_user(name, email):

    connection = sqlite3.connect(
        "database/personal_finance.db"
    )

    cursor = connection.cursor()

    try:
        cursor.execute("""
            INSERT INTO users (name, email)
            VALUES (?, ?)
        """, (name, email))

        connection.commit()

        print("User added successfully!")

    except sqlite3.IntegrityError:
        print("This email is already registered!")

    finally:
        connection.close()


if __name__ == "__main__":
    add_user("Kunal", "kunal@example.com")
