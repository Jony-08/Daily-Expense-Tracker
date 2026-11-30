# 💰 Daily Expense Tracker

## Project Description
Daily Expense Tracker is a Python-based web application developed using Streamlit. It helps users record, manage, monitor and analyze their daily expenses.

The application uses an SQLite database to store expense records permanently.

## Features

- **Dashboard:** View total expenses, today's expenses and monthly expenses.
- **Add Expense:** Add expenses with name, amount, category, date and description.
- **Manage Expenses:** Search, edit, delete and filter expense records.
- **Monthly Budget:** Set a monthly budget and monitor spending.
- **Reports & Analytics:** View category-wise, daily and monthly expense charts.
- **CSV Export:** Download expense records and reports.

## Technologies Used

- Python
- Streamlit
- SQLite
- Pandas
- Matplotlib

## Project Structure

```text
Daily_Expense_Tracker/
│
├── app.py
├── database.py
├── expenses.db
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Install Python
Install Python on your computer.

### 2. Download the Project
Open the project folder in VS Code.

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate Virtual Environment

Windows:

```bash
venv\Scripts\activate
```

### 5. Install Required Libraries

```bash
pip install -r requirements.txt
```

### 6. Run the Application

```bash
streamlit run app.py
```

The application will open in your web browser.

## Database

SQLite is used to store expense information and monthly budgets.

## Project Objective

The main objective of this project is to help users maintain their daily expenses, control their spending and understand their financial habits.

## Developed Using

Python + Streamlit + SQLite

**Project: Daily Expense Tracker**