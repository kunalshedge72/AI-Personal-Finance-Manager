
import sqlite3
import pandas as pd
from pathlib import Path

# Database location
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "personal_finance.db"

# Dataset output location
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)


def prepare_ml_dataset(user_id):

    connection = sqlite3.connect(DB_PATH)

    query = """
        SELECT
            amount,
            description,
            category,
            expense_date
        FROM expenses
        WHERE user_id = ?
    """

    df = pd.read_sql_query(query, connection, params=(user_id,))

    connection.close()

    if df.empty:
        print("No expense records available.")
        return

    # Convert amount into numeric format
    df["amount"] = pd.to_numeric(
        df["amount"], errors="coerce"
    )

    # Remove missing required values
    df = df.dropna(
        subset=["amount", "description", "category"]
    )

    # Remove invalid amounts
    df = df[df["amount"] > 0]

    # Clean text columns
    df["description"] = df["description"].astype(str).str.strip()
    df["category"] = df["category"].astype(str).str.strip().str.title()

    # Remove empty descriptions and categories
    df = df[
        (df["description"] != "") &
        (df["category"] != "")
    ]

    # Remove duplicate training examples
    df = df.drop_duplicates()

    if df.empty:
        print("No valid training records available.")
        return

    # Save dataset
    output_path = DATA_DIR / "expense_ml_dataset.csv"

    df.to_csv(output_path, index=False)

    print("\nML dataset prepared successfully!")

    print("\nDataset:")
    print(df)

    print("\nDataset shape:", df.shape)

    print("\nCategory distribution:")
    print(df["category"].value_counts())

    print("\nSaved location:", output_path)


if __name__ == "__main__":

    prepare_ml_dataset(1)
