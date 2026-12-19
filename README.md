
# AI-Powered Personal Finance Manager

A Python-based personal finance management application built using FastAPI, Streamlit and SQLite. It helps users manage income, expenses, monthly budgets and financial transactions, with machine learning-based expense category prediction and anomaly detection.

## Features

- User and financial record management
- Add, view, update and delete expenses
- Income management
- Monthly budget management
- Financial summary and savings calculation
- Transaction history
- Expense category prediction using Machine Learning
- Unusual expense detection
- Monthly expense prediction
- Financial recommendations


## Application Screenshots

### Financial Overview

![Financial Overview](screenshots/overview.png)


## Technologies Used

- Python
- FastAPI
- Streamlit
- SQLite
- Pandas
- NumPy
- Scikit-learn
- Joblib
- REST API

## Project Structure

```text
AI-Personal-Finance-Manager/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── src/
│   ├── main.py
│   ├── expense.py
│   ├── income.py
│   └── other modules
│
├── database/
├── models/
└── data/
```

## How to Run

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Open the project folder

```bash
cd AI-Personal-Finance-Manager
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the environment (Windows)

```powershell
.venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 6. Start the FastAPI backend

```bash
python -m uvicorn src.main:app --reload
```

API documentation:

http://127.0.0.1:8000/docs

### 7. Start the Streamlit application

Open another terminal:

```bash
python -m streamlit run app.py
```

Application:

http://localhost:8501

## Machine Learning

The application includes:
- TF-IDF and Multinomial Naive Bayes for expense category prediction
- Isolation Forest for anomaly detection
- Linear Regression for monthly expense prediction

## Project Status

Completed initial version with FastAPI backend and Streamlit frontend.

## Author

Kunal Shedge

GitHub: https://github.com/kunalshedge72
