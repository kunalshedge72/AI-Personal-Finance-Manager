
import sqlite3
import pandas as pd
from pathlib import Path

# Database location
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "personal_finance.db"


def clean_expense_data(user_id):

    connection = sqlite3.connect(DB_PATH)

    query = """
        SELECT
            expense_id,
            amount,
            category,
            description,
            expense_date
        FROM expenses
        WHERE user_id = ?
    """

    df = pd.read_sql_query(query, connection, params=(user_id,))

    connection.close()

    print("\n========== ORIGINAL DATA ==========")
    print(df)

    # Check missing values
    print("\nMissing Values:")
    print(df.isnull().sum())

    # Remove duplicate records
    df = df.drop_duplicates()

    # Convert amount into numeric format
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")

    # Remove invalid or missing amounts
    df = df.dropna(subset=["amount"])

    # Convert expense date into datetime
    df["expense_date"] = pd.to_datetime(
        df["expense_date"], errors="coerce"
    )

    # Remove invalid dates
    df = df.dropna(subset=["expense_date"])

    # Remove records with invalid amounts
    df = df[df["amount"] > 0]

    # Clean category text
    df["category"] = df["category"].str.strip().str.title()

    print("\n========== CLEANED DATA ==========")
    print(df)

    print("\n========== CLEANED DATA INFORMATION ==========")
    print(df.info())

    return df


if __name__ == "__main__":

    clean_expense_data(1)
