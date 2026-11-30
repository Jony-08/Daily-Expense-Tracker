
import sqlite3

# Connect to database
def connect_db():
    conn = sqlite3.connect("expenses.db")
    return conn

# Create expense table
def create_table():
    conn = connect_db()
    cursor = conn.cursor()
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS budgets (
        month TEXT PRIMARY KEY,
        amount REAL
    )
""")

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            amount REAL,
            category TEXT,
            date TEXT,
            description TEXT
        )
    """)
    

    conn.commit()
    conn.close()

# Add expense
def add_expense(name, amount, category, date, description):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO expenses
        (name, amount, category, date, description)
        VALUES (?, ?, ?, ?, ?)
    """, (name, amount, category, date, description))

    conn.commit()
    conn.close()

# Get all expenses
def get_expenses():
    conn = connect_db()

    cursor = conn.cursor()

    cursor.execute("SELECT * FROM expenses")

    data = cursor.fetchall()

    conn.close()

    return data

# Delete expense
def delete_expense(expense_id):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM expenses WHERE id = ?",
        (expense_id,)
    )

    conn.commit()
    conn.close()

# Search expenses by name
def search_expenses(search_name):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM expenses WHERE name LIKE ?",
        ('%' + search_name + '%',)
    )

    data = cursor.fetchall()

    conn.close()

    return data
# Save monthly budget
def set_monthly_budget(month, amount):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS budgets (
            month TEXT PRIMARY KEY,
            amount REAL
        )
    """)

    cursor.execute("""
        INSERT OR REPLACE INTO budgets (month, amount)
        VALUES (?, ?)
    """, (month, amount))

    conn.commit()
    conn.close()


# Get monthly budget
def get_monthly_budget(month):
    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT amount FROM budgets WHERE month = ?",
        (month,)
    )

    result = cursor.fetchone()
    conn.close()

    return result[0] if result else 0

# Update existing expense
def update_expense(expense_id, name, amount, category, date, description):

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE expenses
        SET name = ?,
            amount = ?,
            category = ?,
            date = ?,
            description = ?
        WHERE id = ?
    """, (name, amount, category, date, description, expense_id))

    conn.commit()
    conn.close()


