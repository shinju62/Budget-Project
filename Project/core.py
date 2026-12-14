import os
import sqlite3
from dataclasses import dataclass
from datetime import datetime

SORTABLE_COLUMNS = ["created_at", "income", "expenses", "category", "goal"]


@dataclass
class Budget:
    id: int
    income: float
    expenses: float
    category: str
    goal: int
    created_at: str

    def to_dict(self) -> dict:
        return{
            "id": self.id,
            "income": self.income,
            "expenses": self.expenses,
            "category": self.category,
            "goal": self.goal,
            "created_at": self.created_at,
        }

def get_db_path() -> str:
    return os.environ.get("BUDGETS_DB", "budgets.db")

def connect() -> sqlite3.Connection:
    return sqlite3.connect(get_db_path())

def init_db() ->None:
    conn = connect()
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS budgets(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                income REAL NOT NULL,
                expenses REAL NOT NULL,
                category TEXT NOT NULL DEFAULT 'Uncategorized',
                goal INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL
            )    
            """
        )
        conn.commit()
    finally:
        conn.close()

def add_item(income,expenses,goal=0,category="Uncategorized") -> Budget:
    try:
        income = float(income)
    except (TypeError, ValueError):
        raise ValueError("Income must be a valid number.")
    if income < 0:
        raise ValueError("Income can't be negative.")

    try:
        expenses = float(expenses)
    except (TypeError, ValueError):
        raise ValueError("Expenses must be a valid number.")
    if expenses < 0:
        raise ValueError("Expense cannot be negative.")

    try:
        goal = int(goal)
    except (TypeError, ValueError):
        raise ValueError("Goal must be a valid whole number.")
    if goal < 0:
        raise ValueError("Goal cannot be negative.")

    category = str(category).strip() or "Uncategorized"

    created_at = datetime.now().isoformat(timespec="seconds")

    init_db()
    conn = connect()
    try:
        cursor = conn.execute(
            "INSERT INTO budgets (income, expenses, category, goal, created_at) VALUES (?,?,?,?,?)",
            (income, expenses, category, goal, created_at),  
                                                                                 
        )
        conn.commit()
        new_id = cursor.lastrowid
    finally:
        conn.close()

    return Budget(new_id, income, expenses, category, goal, created_at)

def lists_budgets(sort_by="created_at", descending=True) -> list[Budget]:
    """Return every item, sorted by one of SORTABLE_COLUMNS."""
    if sort_by not in SORTABLE_COLUMNS:
        raise ValueError(f"Invalid sorting column: {sort_by}")

    direction = "DESC" if descending else "ASC"
    sql = f"SELECT id, income, expenses, category, goal, created_at FROM budgets ORDER BY {sort_by} {direction}, id {direction}"

    init_db()
    conn = connect()
    try:
        rows = conn.execute(sql).fetchall()
    finally:
        conn.close()

    return [Budget(*row) for row in rows]


def summary_by_category() -> list[dict]:
    """Return total and count per category, biggest total first."""
    init_db()
    conn = connect()
    try:
        rows = conn.execute(
            """
            SELECT category, SUM(expenses), COUNT(*)
            FROM budgets
            GROUP BY category
            ORDER BY SUM(expenses) DESC
            """
        ).fetchall()
    finally:
        conn.close()

    summary = []
    for category, total, count in rows:
        summary.append({"category": category, "total": round(total, 2), "count": count})

    return summary