
import sqlite3


def view_users():

    connection = sqlite3.connect(
        "database/personal_finance.db"
    )

    cursor = connection.cursor()

    cursor.execute("SELECT * FROM users")

    users = cursor.fetchall()

    print("\nRegistered Users")
    print("-------------------------")

    for user in users:
        print("User ID:", user[0])
        print("Name:", user[1])
        print("Email:", user[2])
        print("-------------------------")


    connection.close()


if __name__ == "__main__":
    view_users()
