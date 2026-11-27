import sqlite3
import pandas as pd

DB_NAME = "expenses.db"


def run_query(query, params=()):
    """Insert/Update/Delete ke liye"""
    conn = sqlite3.connect(DB_NAME)
    conn.execute(query, params)
    conn.commit()
    conn.close()


def init_db():
    run_query("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL,
            note TEXT
        )
    """)
    run_query("""
        CREATE TABLE IF NOT EXISTS budgets (
            category TEXT PRIMARY KEY,
            monthly_limit REAL NOT NULL
        )
    """)


def add_expense(date, category, amount, note):
    run_query(
        "INSERT INTO expenses (date, category, amount, note) VALUES (?, ?, ?, ?)",
        (date, category, amount, note),
    )


def get_expenses():
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query("SELECT * FROM expenses ORDER BY date DESC", conn)
    conn.close()
    return df


def delete_expense(expense_id):
    run_query("DELETE FROM expenses WHERE id = ?", (expense_id,))


def set_budget(category, limit):
    run_query(
        "INSERT OR REPLACE INTO budgets (category, monthly_limit) VALUES (?, ?)",
        (category, limit),
    )


def get_budgets():
    conn = sqlite3.connect(DB_NAME)
    df = pd.read_sql_query("SELECT * FROM budgets", conn)
    conn.close()
    return df