
import sqlite3
import re
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import IsolationForest
import joblib

# ================= APPLICATION =================

app = FastAPI(
    title="AI Personal Finance Manager",
    description="Personal Finance Management API",
    version="1.0.0"
)


# ================= DATABASE PATH =================

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "personal_finance.db"


# ================= DATABASE CONNECTION =================

def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


# ================= MODELS =================

class Expense(BaseModel):
    user_id: int
    amount: float = Field(gt=0)
    category: str = Field(min_length=1)
    description: str = ""
    expense_date: str = Field(
        pattern=r"^\d{4}-\d{2}-\d{2}$"
    )


class Income(BaseModel):
    user_id: int
    amount: float = Field(gt=0)
    source: str = Field(min_length=1)
    income_date: str = Field(
        pattern=r"^\d{4}-\d{2}-\d{2}$"
    )


class Budget(BaseModel):
    user_id: int
    category: str = Field(min_length=1)
    amount: float = Field(gt=0)
    month: str = Field(
        pattern=r"^\d{4}-(0[1-9]|1[0-2])$"
    )


class ExpensePredictionRequest(BaseModel):
    description: str = Field(min_length=2, max_length=500)


# ================= HELPER =================

def validate_month(month: str):
    if not re.fullmatch(r"\d{4}-(0[1-9]|1[0-2])", month):
        raise HTTPException(
            status_code=400,
            detail="Month must be in YYYY-MM format"
        )


# ================= HOME APIs =================

@app.get("/")
def home():
    return {
        "message": "Welcome to AI Personal Finance Manager",
        "status": "Running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


# ================= EXPENSE APIs =================

# GET EXPENSES

@app.get("/expenses/{user_id}")
def get_expenses(user_id: int):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT expense_id, user_id, amount,
                   category, description, expense_date
            FROM expenses
            WHERE user_id = ?
            ORDER BY expense_date DESC
        """, (user_id,))

        records = [dict(row) for row in cursor.fetchall()]

        return {
            "user_id": user_id,
            "total_records": len(records),
            "expenses": records
        }

    finally:
        connection.close()


# ADD EXPENSE

@app.post("/expenses")
def add_expense(expense: Expense):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO expenses
            (user_id, amount, category, description, expense_date)
            VALUES (?, ?, ?, ?, ?)
        """, (
            expense.user_id,
            expense.amount,
            expense.category,
            expense.description,
            expense.expense_date
        ))

        connection.commit()

        return {
            "message": "Expense added successfully",
            "expense_id": cursor.lastrowid,
            "amount": expense.amount,
            "category": expense.category
        }

    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=400,
            detail="Invalid user ID or expense data"
        )

    finally:
        connection.close()


# UPDATE EXPENSE

@app.put("/expenses/{expense_id}")
def update_expense(expense_id: int, expense: Expense):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE expenses
            SET amount = ?,
                category = ?,
                description = ?,
                expense_date = ?
            WHERE expense_id = ?
            AND user_id = ?
        """, (
            expense.amount,
            expense.category,
            expense.description,
            expense.expense_date,
            expense_id,
            expense.user_id
        ))

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Expense not found"
            )

        connection.commit()

        return {
            "message": "Expense updated successfully",
            "expense_id": expense_id
        }

    finally:
        connection.close()


# DELETE EXPENSE

@app.delete("/expenses/{expense_id}")
def delete_expense(expense_id: int, user_id: int):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM expenses
            WHERE expense_id = ?
            AND user_id = ?
        """, (expense_id, user_id))

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Expense not found"
            )

        connection.commit()

        return {
            "message": "Expense deleted successfully",
            "expense_id": expense_id
        }

    finally:
        connection.close()


# ================= INCOME APIs =================

# GET INCOME

@app.get("/income/{user_id}")
def get_income(user_id: int):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT income_id, user_id, amount,
                   source, income_date
            FROM income
            WHERE user_id = ?
            ORDER BY income_date DESC
        """, (user_id,))

        records = [dict(row) for row in cursor.fetchall()]

        return {
            "user_id": user_id,
            "total_records": len(records),
            "income": records
        }

    finally:
        connection.close()


# ADD INCOME

@app.post("/income")
def add_income(income: Income):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO income
            (user_id, amount, source, income_date)
            VALUES (?, ?, ?, ?)
        """, (
            income.user_id,
            income.amount,
            income.source,
            income.income_date
        ))

        connection.commit()

        return {
            "message": "Income added successfully",
            "income_id": cursor.lastrowid,
            "amount": income.amount,
            "source": income.source
        }

    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=400,
            detail="Invalid user ID or income data"
        )

    finally:
        connection.close()


# UPDATE INCOME

@app.put("/income/{income_id}")
def update_income(income_id: int, income: Income):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE income
            SET amount = ?,
                source = ?,
                income_date = ?
            WHERE income_id = ?
            AND user_id = ?
        """, (
            income.amount,
            income.source,
            income.income_date,
            income_id,
            income.user_id
        ))

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Income record not found"
            )

        connection.commit()

        return {
            "message": "Income updated successfully",
            "income_id": income_id
        }

    finally:
        connection.close()


# DELETE INCOME

@app.delete("/income/{income_id}")
def delete_income(income_id: int, user_id: int):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM income
            WHERE income_id = ?
            AND user_id = ?
        """, (income_id, user_id))

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Income record not found"
            )

        connection.commit()

        return {
            "message": "Income deleted successfully",
            "income_id": income_id
        }

    finally:
        connection.close()


# ================= BUDGET APIs =================

# GET BUDGETS

@app.get("/budgets/{user_id}")
def get_budgets(user_id: int):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT budget_id, user_id, category, amount, month
            FROM budgets
            WHERE user_id = ?
            ORDER BY month DESC
        """, (user_id,))

        records = [dict(row) for row in cursor.fetchall()]

        return {
            "user_id": user_id,
            "total_records": len(records),
            "budgets": records
        }

    finally:
        connection.close()


# ADD BUDGET

@app.post("/budgets")
def add_budget(budget: Budget):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            INSERT INTO budgets
            (user_id, category, amount, month)
            VALUES (?, ?, ?, ?)
        """, (
            budget.user_id,
            budget.category,
            budget.amount,
            budget.month
        ))

        connection.commit()

        return {
            "message": "Budget added successfully",
            "budget_id": cursor.lastrowid,
            "category": budget.category,
            "amount": budget.amount
        }

    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=400,
            detail="Budget already exists for this category and month, or invalid user ID"
        )

    finally:
        connection.close()


# UPDATE BUDGET

@app.put("/budgets/{budget_id}")
def update_budget(budget_id: int, budget: Budget):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE budgets
            SET category = ?,
                amount = ?,
                month = ?
            WHERE budget_id = ?
            AND user_id = ?
        """, (
            budget.category,
            budget.amount,
            budget.month,
            budget_id,
            budget.user_id
        ))

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Budget not found"
            )

        connection.commit()

        return {
            "message": "Budget updated successfully",
            "budget_id": budget_id
        }

    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=400,
            detail="A budget already exists for this category and month"
        )

    finally:
        connection.close()


# DELETE BUDGET

@app.delete("/budgets/{budget_id}")
def delete_budget(budget_id: int, user_id: int):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM budgets
            WHERE budget_id = ?
            AND user_id = ?
        """, (budget_id, user_id))

        if cursor.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Budget not found"
            )

        connection.commit()

        return {
            "message": "Budget deleted successfully",
            "budget_id": budget_id
        }

    finally:
        connection.close()


# ================= BUDGET ANALYSIS API =================

@app.get("/budget-analysis/{user_id}/{month}")
def budget_analysis(user_id: int, month: str):

    validate_month(month)

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                b.budget_id,
                b.category,
                b.amount AS budget_amount,
                COALESCE(SUM(e.amount), 0) AS total_spent,
                b.amount - COALESCE(SUM(e.amount), 0)
                    AS remaining_amount
            FROM budgets b

            LEFT JOIN expenses e
                ON b.user_id = e.user_id
                AND b.category = e.category
                AND substr(e.expense_date, 1, 7) = b.month

            WHERE b.user_id = ?
            AND b.month = ?

            GROUP BY
                b.budget_id,
                b.category,
                b.amount

            ORDER BY b.category
        """, (user_id, month))

        records = []

        for row in cursor.fetchall():

            record = dict(row)

            if record["total_spent"] > record["budget_amount"]:
                record["status"] = "Over Budget"
            else:
                record["status"] = "Within Budget"

            records.append(record)

        return {
            "user_id": user_id,
            "month": month,
            "total_categories": len(records),
            "analysis": records
        }

    finally:
        connection.close()


# ================= MONTHLY FINANCIAL SUMMARY API =================

@app.get("/financial-summary/{user_id}/{month}")
def financial_summary(user_id: int, month: str):

    validate_month(month)

    connection = get_connection()

    try:
        cursor = connection.cursor()

        # Calculate total income

        cursor.execute("""
            SELECT COALESCE(SUM(amount), 0)
            FROM income
            WHERE user_id = ?
            AND substr(income_date, 1, 7) = ?
        """, (user_id, month))

        total_income = cursor.fetchone()[0]

        # Calculate total expenses

        cursor.execute("""
            SELECT COALESCE(SUM(amount), 0)
            FROM expenses
            WHERE user_id = ?
            AND substr(expense_date, 1, 7) = ?
        """, (user_id, month))

        total_expenses = cursor.fetchone()[0]

        # Calculate savings

        savings = total_income - total_expenses

        # Calculate savings percentage

        savings_rate = (
            (savings / total_income) * 100
            if total_income > 0 else 0
        )

        return {
            "user_id": user_id,
            "month": month,
            "total_income": round(total_income, 2),
            "total_expenses": round(total_expenses, 2),
            "savings": round(savings, 2),
            "savings_rate": round(savings_rate, 2)
        }

    finally:
        connection.close()


# ================= TRANSACTION HISTORY API =================

@app.get("/transactions/{user_id}")
def get_transaction_history(user_id: int):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                income_id AS transaction_id,
                user_id,
                amount,
                source AS category,
                source AS description,
                income_date AS transaction_date,
                'Income' AS transaction_type
            FROM income
            WHERE user_id = ?

            UNION ALL

            SELECT
                expense_id AS transaction_id,
                user_id,
                amount,
                category,
                description,
                expense_date AS transaction_date,
                'Expense' AS transaction_type
            FROM expenses
            WHERE user_id = ?

            ORDER BY transaction_date DESC, transaction_id DESC
        """, (user_id, user_id))

        transactions = [
            dict(row) for row in cursor.fetchall()
        ]

        return {
            "user_id": user_id,
            "total_records": len(transactions),
            "transactions": transactions
        }

    except sqlite3.Error as error:
        raise HTTPException(
            status_code=500,
            detail=f"Database error: {error}"
        )

    finally:
        connection.close()

# ================= FINANCIAL STATISTICS API =================

@app.get("/financial-statistics/{user_id}")
def financial_statistics(user_id: int):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT amount
            FROM expenses
            WHERE user_id = ?
            ORDER BY expense_date
        """, (user_id,))

        rows = cursor.fetchall()

        amounts = np.array(
            [row["amount"] for row in rows],
            dtype=float
        )

        if len(amounts) == 0:
            return {
                "user_id": user_id,
                "total_expenses": 0,
                "average_expense": 0,
                "highest_expense": 0,
                "lowest_expense": 0,
                "standard_deviation": 0,
                "total_records": 0
            }

        return {
            "user_id": user_id,
            "total_expenses": round(float(np.sum(amounts)), 2),
            "average_expense": round(float(np.mean(amounts)), 2),
            "highest_expense": round(float(np.max(amounts)), 2),
            "lowest_expense": round(float(np.min(amounts)), 2),
            "standard_deviation": round(float(np.std(amounts)), 2),
            "total_records": int(len(amounts))
        }

    finally:
        connection.close()


# ================= MONTHLY EXPENSE TRENDS API =================

@app.get("/monthly-trends/{user_id}")
def monthly_trends(user_id: int):

    connection = get_connection()

    try:
        query = """
            SELECT expense_date, amount
            FROM expenses
            WHERE user_id = ?
            ORDER BY expense_date
        """

        df = pd.read_sql_query(
            query,
            connection,
            params=(user_id,)
        )

        if df.empty:
            return {
                "user_id": user_id,
                "total_months": 0,
                "monthly_trends": []
            }

        df["expense_date"] = pd.to_datetime(
            df["expense_date"],
            errors="coerce"
        )

        df["amount"] = pd.to_numeric(
            df["amount"],
            errors="coerce"
        )

        df = df.dropna(
            subset=["expense_date", "amount"]
        )

        df["month"] = df["expense_date"].dt.strftime("%Y-%m")

        monthly_data = (
            df.groupby("month")["amount"]
            .sum()
            .reset_index()
        )

        monthly_data = monthly_data.sort_values("month")

        records = [
            {
                "month": row["month"],
                "total_expenses": round(float(row["amount"]), 2)
            }
            for _, row in monthly_data.iterrows()
        ]

        return {
            "user_id": user_id,
            "total_months": len(records),
            "monthly_trends": records
        }

    finally:
        connection.close()

# ================= EXPENSE PREDICTION API =================

@app.get("/expense-prediction/{user_id}")
def predict_monthly_expenses(user_id: int):

    connection = get_connection()

    try:
        query = """
            SELECT expense_date, amount
            FROM expenses
            WHERE user_id = ?
            ORDER BY expense_date
        """

        df = pd.read_sql_query(
            query,
            connection,
            params=(user_id,)
        )

        if df.empty:
            return {
                "user_id": user_id,
                "status": "No Data",
                "message": "No expense records found."
            }

        df["expense_date"] = pd.to_datetime(
            df["expense_date"],
            errors="coerce"
        )

        df["amount"] = pd.to_numeric(
            df["amount"],
            errors="coerce"
        )

        df = df.dropna(
            subset=["expense_date", "amount"]
        )

        df["month"] = df["expense_date"].dt.to_period("M")

        monthly = (
            df.groupby("month")["amount"]
            .sum()
            .reset_index()
            .sort_values("month")
        )

        if len(monthly) < 3:
            return {
                "user_id": user_id,
                "status": "Insufficient Data",
                "available_months": len(monthly),
                "required_months": 3,
                "message": "Add expenses across at least 3 different months to generate a prediction."
            }

        # Prepare training data
        X = monthly["month"].apply(
            lambda period: period.ordinal
        ).values.reshape(-1, 1)

        y = monthly["amount"].values

        # Train Machine Learning model
        model = LinearRegression()
        model.fit(X, y)

        # Predict next month
        last_month = monthly["month"].max()
        next_month = last_month + 1

        prediction = model.predict(
            [[next_month.ordinal]]
        )[0]

        prediction = max(0, float(prediction))

        return {
            "user_id": user_id,
            "status": "Prediction Generated",
            "months_used": len(monthly),
            "next_month": str(next_month),
            "predicted_expenses": round(prediction, 2),
            "model": "Linear Regression"
        }

    finally:
        connection.close()

# ================= ANOMALY DETECTION API =================

@app.get("/anomaly-detection/{user_id}")
def detect_expense_anomalies(user_id: int):

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT expense_id, amount, category,
                   description, expense_date
            FROM expenses
            WHERE user_id = ?
            ORDER BY expense_date
        """, (user_id,))

        rows = cursor.fetchall()

        if len(rows) < 5:
            return {
                "user_id": user_id,
                "status": "Insufficient Data",
                "available_records": len(rows),
                "required_records": 5,
                "message": "At least 5 expense records are required."
            }

        df = pd.DataFrame(
            [dict(row) for row in rows]
        )

        df["amount"] = pd.to_numeric(
            df["amount"], errors="coerce"
        )

        df = df.dropna(subset=["amount"])

        if len(df) < 5:
            return {
                "user_id": user_id,
                "status": "Insufficient Data",
                "available_records": len(df),
                "required_records": 5
            }

        # Prepare data for Machine Learning
        X = df[["amount"]].values

        model = IsolationForest(
            contamination=0.10,
            random_state=42
        )

        predictions = model.fit_predict(X)

        df["anomaly_status"] = [
            "Unusual Expense" if value == -1
            else "Normal Expense"
            for value in predictions
        ]

        anomalies = df[
            df["anomaly_status"] == "Unusual Expense"
        ]

        return {
            "user_id": user_id,
            "status": "Analysis Completed",
            "total_records": int(len(df)),
            "normal_expenses": int(
                (predictions == 1).sum()
            ),
            "unusual_expenses": int(
                (predictions == -1).sum()
            ),
            "anomalies": anomalies.to_dict(
                orient="records"
            )
        }

    finally:
        connection.close()

# ================= AI EXPENSE CATEGORY PREDICTION API =================

@app.post("/predict-expense-category")
def predict_expense_category(request: ExpensePredictionRequest):

    description = request.description.strip()

    if len(description) < 2:
        raise HTTPException(
            status_code=400,
            detail="Please enter an expense description with at least 2 characters."
        )

    model_path = BASE_DIR / "models" / "expense_category_model.joblib"

    if not model_path.exists():
        raise HTTPException(
            status_code=503,
            detail="Trained ML model not found. Run src/train_expense_model.py first."
        )

    try:
        model = joblib.load(model_path)

        predicted_category = model.predict([description])[0]

        result = {
            "description": description,
            "predicted_category": str(predicted_category),
            "model": "TF-IDF + Multinomial Naive Bayes"
        }

        if hasattr(model, "predict_proba"):
            probabilities = model.predict_proba([description])[0]
            result["category_probabilities"] = {
                str(category): round(float(probability) * 100, 2)
                for category, probability in zip(model.classes_, probabilities)
            }

        return result

    except HTTPException:
        raise

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Expense category prediction failed: {str(error)}"
        )
# ================= FINANCIAL RECOMMENDATIONS API =================

@app.get("/financial-recommendations/{user_id}/{month}")
def financial_recommendations(user_id: int, month: str):

    validate_month(month)

    connection = get_connection()

    try:
        cursor = connection.cursor()

        # 1. Calculate monthly income
        cursor.execute("""
            SELECT COALESCE(SUM(amount), 0)
            FROM income
            WHERE user_id = ?
            AND substr(income_date, 1, 7) = ?
        """, (user_id, month))

        total_income = float(cursor.fetchone()[0])

        # 2. Calculate monthly expenses
        cursor.execute("""
            SELECT COALESCE(SUM(amount), 0)
            FROM expenses
            WHERE user_id = ?
            AND substr(expense_date, 1, 7) = ?
        """, (user_id, month))

        total_expenses = float(cursor.fetchone()[0])

        # 3. Calculate savings
        savings = total_income - total_expenses

        savings_rate = (
            (savings / total_income) * 100
            if total_income > 0 else 0
        )

        # 4. Find category-wise expenses
        cursor.execute("""
            SELECT category, SUM(amount) AS total_spent
            FROM expenses
            WHERE user_id = ?
            AND substr(expense_date, 1, 7) = ?
            GROUP BY category
            ORDER BY total_spent DESC
        """, (user_id, month))

        category_expenses = [
            dict(row) for row in cursor.fetchall()
        ]

        # 5. Find budget performance
        cursor.execute("""
            SELECT
                b.category,
                b.amount AS budget_amount,
                COALESCE(SUM(e.amount), 0) AS total_spent
            FROM budgets b
            LEFT JOIN expenses e
                ON b.user_id = e.user_id
                AND b.category = e.category
                AND substr(e.expense_date, 1, 7) = b.month
            WHERE b.user_id = ?
            AND b.month = ?
            GROUP BY b.budget_id, b.category, b.amount
        """, (user_id, month))

        budgets = [
            dict(row) for row in cursor.fetchall()
        ]

        # 6. Generate recommendations
        recommendations = []

        if total_income == 0:
            recommendations.append(
                "Add your monthly income to receive accurate savings recommendations."
            )

        if total_expenses > total_income and total_income > 0:
            recommendations.append(
                "Your expenses exceed your income. Reduce non-essential spending."
            )

        elif savings_rate < 20 and total_income > 0:
            recommendations.append(
                "Your savings rate is below 20%. Try to reduce unnecessary expenses."
            )

        elif savings_rate >= 20:
            recommendations.append(
                "Good job! You are saving at least 20% of your monthly income."
            )

        if category_expenses:
            highest_category = category_expenses[0]

            recommendations.append(
                f"Your highest spending category is "
                f"{highest_category['category']} "
                f"with spending of Rs. {highest_category['total_spent']:.2f}."
            )

        for budget in budgets:

            if budget["total_spent"] > budget["budget_amount"]:
                recommendations.append(
                    f"You exceeded your {budget['category']} budget. "
                    f"Reduce spending in this category."
                )

            elif budget["total_spent"] >= budget["budget_amount"] * 0.8:
                recommendations.append(
                    f"You have used at least 80% of your "
                    f"{budget['category']} budget. Spend carefully."
                )

        if not recommendations:
            recommendations.append(
                "Keep recording your income and expenses to receive better recommendations."
            )

        return {
            "user_id": user_id,
            "month": month,
            "total_income": round(total_income, 2),
            "total_expenses": round(total_expenses, 2),
            "savings": round(savings, 2),
            "savings_rate": round(savings_rate, 2),
            "category_expenses": category_expenses,
            "budget_analysis": budgets,
            "recommendations": recommendations
        }

    finally:
        connection.close()