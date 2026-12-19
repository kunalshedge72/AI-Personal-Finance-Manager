
import streamlit as st
import requests
import pandas as pd
from datetime import date, datetime

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="AI Personal Finance Manager",
    page_icon="💰",
    layout="wide"
)

# --------------------------------------------------
# CUSTOM STYLING
# --------------------------------------------------

st.markdown("""
<style>
    .main {
        background-color: #f5f7fb;
    }

    .block-container {
        padding-top: 2rem;
    }

    [data-testid="stMetric"] {
        background-color: white;
        padding: 18px;
        border-radius: 12px;
        border: 1px solid #e6eaf0;
    }

    div[data-testid="stForm"] {
        background-color: white;
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #e6eaf0;
    }

    h1, h2, h3 {
        color: #183153;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# API CONFIGURATION
# --------------------------------------------------

st.sidebar.title("💰 Finance Manager")

API_URL = st.sidebar.text_input(
    "Backend API URL",
    value="http://127.0.0.1:8000"
).strip().rstrip("/")

user_id = st.sidebar.number_input(
    "User ID",
    min_value=1,
    value=1,
    step=1
)

selected_month = st.sidebar.text_input(
    "Month (YYYY-MM)",
    value=datetime.now().strftime("%Y-%m")
).strip()


# --------------------------------------------------
# API HELPER FUNCTIONS
# --------------------------------------------------

def api_get(endpoint):
    try:
        response = requests.get(
            f"{API_URL}{endpoint}",
            timeout=10
        )
        response.raise_for_status()
        return response.json()

    except requests.exceptions.ConnectionError:
        st.error(
            "Cannot connect to FastAPI. "
            "Please start your backend in another terminal."
        )
        return None

    except requests.exceptions.HTTPError:
        try:
            detail = response.json()
        except ValueError:
            detail = response.text

        st.error(f"API Error: {detail}")
        return None

    except requests.exceptions.RequestException as error:
        st.error(f"Request failed: {error}")
        return None


def api_post(endpoint, data):
    try:
        response = requests.post(
            f"{API_URL}{endpoint}",
            json=data,
            timeout=10
        )
        response.raise_for_status()
        return response.json()

    except requests.exceptions.RequestException as error:
        try:
            detail = response.json()
        except Exception:
            detail = str(error)

        st.error(f"Could not save data: {detail}")
        return None


def api_put(endpoint, data):
    try:
        response = requests.put(
            f"{API_URL}{endpoint}",
            json=data,
            timeout=10
        )
        response.raise_for_status()

        if response.content:
            return response.json()

        return {"message": "Updated successfully"}

    except requests.exceptions.RequestException as error:
        try:
            detail = response.json()
        except Exception:
            detail = str(error)

        st.error(f"Could not update data: {detail}")
        return None


def api_delete(endpoint):
    try:
        response = requests.delete(
            f"{API_URL}{endpoint}",
            timeout=10
        )
        response.raise_for_status()

        if response.content:
            return response.json()

        return {"message": "Deleted successfully"}

    except requests.exceptions.RequestException as error:
        try:
            detail = response.json()
        except Exception:
            detail = str(error)

        st.error(f"Could not delete data: {detail}")
        return None


def show_table(records):
    if records:
        st.dataframe(
            pd.DataFrame(records),
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("No records found.")


def format_currency(value):
    try:
        return f"₹{float(value):,.2f}"
    except (ValueError, TypeError):
        return "₹0.00"


# --------------------------------------------------
# CHECK BACKEND CONNECTION
# --------------------------------------------------

health = api_get("/health")

if health is None:
    st.warning(
        "Start your FastAPI backend first, then refresh this page."
    )
    st.code("python -m uvicorn src.main:app --reload")
    st.stop()


# --------------------------------------------------
# SIDEBAR NAVIGATION
# --------------------------------------------------

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Expenses",
        "Income",
        "Budgets",
        "Transactions",
        "AI Insights"
    ]
)

st.sidebar.divider()
st.sidebar.caption("AI Personal Finance Manager")
st.sidebar.caption("Python • FastAPI • SQLite • Streamlit")


# --------------------------------------------------
# OVERVIEW PAGE
# --------------------------------------------------

if page == "Overview":

    st.title("📊 Financial Overview")
    st.write("Your personal finance summary.")

    summary = api_get(
        f"/financial-summary/{user_id}/{selected_month}"
    )

    if summary is not None:

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "Total Income",
            format_currency(summary.get("total_income", 0))
        )

        col2.metric(
            "Total Expenses",
            format_currency(summary.get("total_expenses", 0))
        )

        col3.metric(
            "Savings",
            format_currency(summary.get("savings", 0))
        )

        col4.metric(
            "Savings Rate",
            f"{summary.get('savings_rate', 0):.2f}%"
        )

    st.divider()

    st.subheader("Recent Transactions")

    transaction_data = api_get(
        f"/transactions/{user_id}"
    )

    if transaction_data is not None:
        transactions = transaction_data.get("transactions", [])

        if transactions:
            show_table(transactions[:10])
        else:
            st.info("No transactions available yet.")

    st.divider()

    st.subheader("Budget Status")

    budget_data = api_get(
        f"/budget-analysis/{user_id}/{selected_month}"
    )

    if budget_data is not None:
        budget_records = budget_data.get("analysis", [])
        show_table(budget_records)


# --------------------------------------------------
# EXPENSES PAGE
# --------------------------------------------------

elif page == "Expenses":

    st.title("💸 Expense Management")

    tab1, tab2, tab3 = st.tabs(
        ["Add Expense", "View Expenses", "Update / Delete"]
    )

    categories = [
        "Food",
        "Shopping",
        "Travel",
        "Entertainment",
        "Bills",
        "Other"
    ]

    # ADD EXPENSE

    with tab1:

        st.subheader("Add New Expense")

        with st.form("add_expense_form"):

            amount = st.number_input(
                "Amount (₹)",
                min_value=1.0,
                step=100.0
            )

            category = st.selectbox(
                "Category",
                categories
            )

            description = st.text_input(
                "Description",
                placeholder="Example: Lunch at restaurant"
            )

            expense_date = st.date_input(
                "Expense Date",
                value=date.today()
            )

            submitted = st.form_submit_button(
                "Add Expense",
                use_container_width=True
            )

            if submitted:

                if not description.strip():
                    st.warning("Please enter a description.")

                else:
                    payload = {
                        "user_id": int(user_id),
                        "amount": amount,
                        "category": category,
                        "description": description,
                        "expense_date": expense_date.isoformat()
                    }

                    result = api_post(
                        "/expenses",
                        payload
                    )

                    if result is not None:
                        st.success("Expense added successfully!")
                        st.rerun()

    # VIEW EXPENSES

    with tab2:

        st.subheader("All Expenses")

        expense_data = api_get(
            f"/expenses/{user_id}"
        )

        if expense_data is not None:
            expenses = expense_data.get("expenses", [])
            show_table(expenses)

    # UPDATE / DELETE

    with tab3:

        st.subheader("Update or Delete Expense")

        expense_data = api_get(
            f"/expenses/{user_id}"
        )

        if expense_data is not None:

            expenses = expense_data.get("expenses", [])

            if expenses:

                expense_ids = [
                    item["expense_id"]
                    for item in expenses
                ]

                selected_id = st.selectbox(
                    "Select Expense ID",
                    expense_ids
                )

                selected_expense = next(
                    item for item in expenses
                    if item["expense_id"] == selected_id
                )

                st.write("Selected expense:")
                st.json(selected_expense)

                with st.form("update_expense_form"):

                    new_amount = st.number_input(
                        "Amount (₹)",
                        min_value=1.0,
                        value=float(selected_expense["amount"])
                    )

                    current_category = selected_expense["category"]

                    category_index = (
                        categories.index(current_category)
                        if current_category in categories
                        else len(categories) - 1
                    )

                    new_category = st.selectbox(
                        "Category",
                        categories,
                        index=category_index
                    )

                    new_description = st.text_input(
                        "Description",
                        value=selected_expense.get("description") or ""
                    )

                    try:
                        current_date = date.fromisoformat(
                            selected_expense["expense_date"]
                        )
                    except (ValueError, TypeError, KeyError):
                        current_date = date.today()

                    new_date = st.date_input(
                        "Expense Date",
                        value=current_date
                    )

                    update_button = st.form_submit_button(
                        "Update Expense"
                    )

                    if update_button:

                        payload = {
                            "user_id": int(user_id),
                            "amount": new_amount,
                            "category": new_category,
                            "description": new_description,
                            "expense_date": new_date.isoformat()
                        }

                        result = api_put(
                            f"/expenses/{selected_id}",
                            payload
                        )

                        if result is not None:
                            st.success("Expense updated!")
                            st.rerun()

                st.warning(
                    "Deleting an expense permanently removes it from your database."
                )

                confirm_delete = st.checkbox(
                    f"I confirm deletion of expense ID {selected_id}"
                )

                if st.button(
                    "Delete Selected Expense",
                    type="secondary"
                ):

                    if confirm_delete:

                        result = api_delete(
                            f"/expenses/{selected_id}?user_id={user_id}"
                        )

                        if result is not None:
                            st.success("Expense deleted.")
                            st.rerun()

                    else:
                        st.warning("Please confirm before deleting.")

            else:
                st.info("No expenses available to update or delete.")


# --------------------------------------------------
# INCOME PAGE
# --------------------------------------------------

elif page == "Income":

    st.title("💰 Income Management")

    tab1, tab2, tab3 = st.tabs(
        ["Add Income", "View Income", "Update / Delete"]
    )

    # ADD INCOME

    with tab1:

        st.subheader("Add New Income")

        with st.form("add_income_form"):

            amount = st.number_input(
                "Amount (₹)",
                min_value=1.0,
                step=1000.0
            )

            source = st.selectbox(
                "Income Source",
                [
                    "Salary",
                    "Business",
                    "Freelancing",
                    "Investment",
                    "Other"
                ]
            )

            income_date = st.date_input(
                "Income Date",
                value=date.today()
            )

            submitted = st.form_submit_button(
                "Add Income",
                use_container_width=True
            )

            if submitted:

                payload = {
                    "user_id": int(user_id),
                    "amount": amount,
                    "source": source,
                    "income_date": income_date.isoformat()
                }

                result = api_post(
                    "/income",
                    payload
                )

                if result is not None:
                    st.success("Income added successfully!")
                    st.rerun()

    # VIEW INCOME

    with tab2:

        st.subheader("All Income Records")

        income_data = api_get(
            f"/income/{user_id}"
        )

        if income_data is not None:
            income_records = income_data.get("income", [])
            show_table(income_records)

    # UPDATE / DELETE INCOME

    with tab3:

        st.subheader("Update or Delete Income")

        income_data = api_get(
            f"/income/{user_id}"
        )

        if income_data is not None:

            income_records = income_data.get("income", [])

            if income_records:

                income_ids = [
                    item["income_id"]
                    for item in income_records
                ]

                selected_id = st.selectbox(
                    "Select Income ID",
                    income_ids
                )

                selected_income = next(
                    item for item in income_records
                    if item["income_id"] == selected_id
                )

                st.json(selected_income)

                with st.form("update_income_form"):

                    new_amount = st.number_input(
                        "Amount (₹)",
                        min_value=1.0,
                        value=float(selected_income["amount"])
                    )

                    sources = [
                        "Salary",
                        "Business",
                        "Freelancing",
                        "Investment",
                        "Other"
                    ]

                    current_source = selected_income["source"]

                    source_index = (
                        sources.index(current_source)
                        if current_source in sources
                        else 0
                    )

                    new_source = st.selectbox(
                        "Income Source",
                        sources,
                        index=source_index
                    )

                    try:
                        current_date = date.fromisoformat(
                            selected_income["income_date"]
                        )
                    except (ValueError, TypeError, KeyError):
                        current_date = date.today()

                    new_date = st.date_input(
                        "Income Date",
                        value=current_date
                    )

                    update_button = st.form_submit_button(
                        "Update Income"
                    )

                    if update_button:

                        payload = {
                            "user_id": int(user_id),
                            "amount": new_amount,
                            "source": new_source,
                            "income_date": new_date.isoformat()
                        }

                        result = api_put(
                            f"/income/{selected_id}",
                            payload
                        )

                        if result is not None:
                            st.success("Income updated!")
                            st.rerun()

                st.warning(
                    "Deleting an income record permanently removes it."
                )

                confirm_delete = st.checkbox(
                    f"I confirm deletion of income ID {selected_id}"
                )

                if st.button("Delete Selected Income"):

                    if confirm_delete:

                        result = api_delete(
                            f"/income/{selected_id}?user_id={user_id}"
                        )

                        if result is not None:
                            st.success("Income deleted.")
                            st.rerun()

                    else:
                        st.warning("Please confirm before deleting.")

            else:
                st.info("No income records available.")


# --------------------------------------------------
# BUDGET PAGE
# --------------------------------------------------

elif page == "Budgets":

    st.title("🎯 Budget Management")

    tab1, tab2, tab3 = st.tabs(
        ["Create Budget", "View Budgets", "Update / Delete"]
    )

    categories = [
        "Food",
        "Shopping",
        "Travel",
        "Entertainment",
        "Bills",
        "Other"
    ]

    # CREATE BUDGET

    with tab1:

        st.subheader("Set Monthly Budget")

        with st.form("create_budget_form"):

            category = st.selectbox(
                "Category",
                categories
            )

            amount = st.number_input(
                "Budget Amount (₹)",
                min_value=1.0,
                step=500.0
            )

            month = st.text_input(
                "Month (YYYY-MM)",
                value=selected_month
            )

            submitted = st.form_submit_button(
                "Create Budget",
                use_container_width=True
            )

            if submitted:

                try:
                    datetime.strptime(month, "%Y-%m")

                    payload = {
                        "user_id": int(user_id),
                        "category": category,
                        "amount": amount,
                        "month": month
                    }

                    result = api_post(
                        "/budgets",
                        payload
                    )

                    if result is not None:
                        st.success("Budget created successfully!")
                        st.rerun()

                except ValueError:
                    st.error("Enter the month in YYYY-MM format.")

    # VIEW BUDGETS

    with tab2:

        st.subheader("All Budgets")

        budget_data = api_get(
            f"/budgets/{user_id}"
        )

        if budget_data is not None:
            budgets = budget_data.get("budgets", [])
            show_table(budgets)

        st.divider()

        st.subheader(f"Budget Analysis — {selected_month}")

        analysis_data = api_get(
            f"/budget-analysis/{user_id}/{selected_month}"
        )

        if analysis_data is not None:
            analysis = analysis_data.get("analysis", [])
            show_table(analysis)

    # UPDATE / DELETE BUDGET

    with tab3:

        st.subheader("Update or Delete Budget")

        budget_data = api_get(
            f"/budgets/{user_id}"
        )

        if budget_data is not None:

            budgets = budget_data.get("budgets", [])

            if budgets:

                budget_ids = [
                    item["budget_id"]
                    for item in budgets
                ]

                selected_id = st.selectbox(
                    "Select Budget ID",
                    budget_ids
                )

                selected_budget = next(
                    item for item in budgets
                    if item["budget_id"] == selected_id
                )

                st.json(selected_budget)

                with st.form("update_budget_form"):

                    current_category = selected_budget["category"]

                    category_index = (
                        categories.index(current_category)
                        if current_category in categories
                        else 0
                    )

                    new_category = st.selectbox(
                        "Category",
                        categories,
                        index=category_index
                    )

                    new_amount = st.number_input(
                        "Budget Amount (₹)",
                        min_value=1.0,
                        value=float(selected_budget["amount"])
                    )

                    new_month = st.text_input(
                        "Month (YYYY-MM)",
                        value=selected_budget["month"]
                    )

                    update_button = st.form_submit_button(
                        "Update Budget"
                    )

                    if update_button:

                        try:
                            datetime.strptime(new_month, "%Y-%m")

                            payload = {
                                "user_id": int(user_id),
                                "category": new_category,
                                "amount": new_amount,
                                "month": new_month
                            }

                            result = api_put(
                                f"/budgets/{selected_id}",
                                payload
                            )

                            if result is not None:
                                st.success("Budget updated!")
                                st.rerun()

                        except ValueError:
                            st.error("Enter the month in YYYY-MM format.")

                confirm_delete = st.checkbox(
                    f"I confirm deletion of budget ID {selected_id}"
                )

                if st.button("Delete Selected Budget"):

                    if confirm_delete:

                        result = api_delete(
                            f"/budgets/{selected_id}?user_id={user_id}"
                        )

                        if result is not None:
                            st.success("Budget deleted.")
                            st.rerun()

                    else:
                        st.warning("Please confirm before deleting.")

            else:
                st.info("No budgets available.")


# --------------------------------------------------
# TRANSACTION HISTORY PAGE
# --------------------------------------------------

elif page == "Transactions":

    st.title("📋 Transaction History")

    transaction_data = api_get(
        f"/transactions/{user_id}"
    )

    if transaction_data is not None:

        transactions = transaction_data.get("transactions", [])

        if transactions:

            df = pd.DataFrame(transactions)

            st.metric(
                "Total Transactions",
                len(df)
            )

            if "transaction_type" in df.columns:

                transaction_types = [
                    "All"
                ] + sorted(
                    df["transaction_type"]
                    .dropna()
                    .astype(str)
                    .unique()
                    .tolist()
                )

                selected_type = st.selectbox(
                    "Filter by Transaction Type",
                    transaction_types
                )

                if selected_type != "All":
                    df = df[
                        df["transaction_type"] == selected_type
                    ]

            st.dataframe(
                df,
                use_container_width=True,
                hide_index=True
            )

            csv_data = df.to_csv(index=False).encode("utf-8")

            st.download_button(
                "Download Transactions CSV",
                data=csv_data,
                file_name="finance_transactions.csv",
                mime="text/csv"
            )

        else:
            st.info("No transactions found.")


# --------------------------------------------------
# AI INSIGHTS PAGE
# --------------------------------------------------

elif page == "AI Insights":

    st.title("🤖 AI Financial Insights")

    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "Expense Prediction",
            "Anomaly Detection",
            "Recommendations",
            "Statistics"
        ]
    )

    # EXPENSE CATEGORY PREDICTION

    with tab1:

        st.subheader("Predict Expense Category")

        st.write(
            "Enter an expense description. "
            "The trained machine learning model will predict its category."
        )

        with st.form("prediction_form"):

            description = st.text_input(
                "Expense Description",
                placeholder="Example: Dinner at restaurant"
            )

            submitted = st.form_submit_button(
                "Predict Category"
            )

            if submitted:

                if description.strip():

                    result = api_post(
                        "/predict-expense-category",
                        {"description": description}
                    )

                    if result is not None:
                        st.success("Prediction completed!")
                        st.json(result)

                else:
                    st.warning("Enter an expense description.")

        st.divider()

        st.subheader("Monthly Expense Prediction")

        if st.button("Predict Future Expenses"):

            prediction = api_get(
                f"/expense-prediction/{user_id}"
            )

            if prediction is not None:
                st.json(prediction)

    # ANOMALY DETECTION

    with tab2:

        st.subheader("Unusual Expense Detection")

        st.write(
            "Find expenses that the anomaly detection model "
            "identifies as unusual."
        )

        if st.button("Run Anomaly Detection"):

            anomalies = api_get(
                f"/anomaly-detection/{user_id}"
            )

            if anomalies is not None:
                st.json(anomalies)

    # FINANCIAL RECOMMENDATIONS

    with tab3:

        st.subheader("Financial Recommendations")

        st.write(
            "Get recommendations based on your income, "
            "expenses and savings."
        )

        if st.button("Generate Recommendations"):

            recommendations = api_get(
                f"/financial-recommendations/{user_id}/{selected_month}"
            )

            if recommendations is not None:
                st.json(recommendations)

    # FINANCIAL STATISTICS

    with tab4:

        st.subheader("Financial Statistics")

        if st.button("Load Financial Statistics"):

            statistics = api_get(
                f"/financial-statistics/{user_id}"
            )

            if statistics is not None:
                st.json(statistics)

        st.divider()

        st.subheader("Monthly Trends")

        if st.button("Load Monthly Trends"):

            trends = api_get(
                f"/monthly-trends/{user_id}"
            )

            if trends is not None:
                st.json(trends)


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.sidebar.divider()
st.sidebar.caption("Built with Python and Streamlit")
