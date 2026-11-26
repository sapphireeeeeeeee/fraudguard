import sqlite3
from datetime import datetime

DB_PATH = "data/fraudguard.db"


def get_connection():
    return sqlite3.connect(DB_PATH)


def initialize_database():
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            amount REAL,
            fraud_probability REAL,
            risk_level TEXT,
            behavior_score REAL,
            action TEXT
        )
    """)

    conn.commit()
    conn.close()


def save_transaction(
    amount,
    fraud_probability,
    risk_level,
    behavior_score,
    action
):
    conn = get_connection()

    conn.execute("""
        INSERT INTO transactions
        (timestamp, amount, fraud_probability, risk_level, behavior_score, action)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        datetime.now().isoformat(),
        amount,
        fraud_probability,
        risk_level,
        behavior_score,
        action
    ))

    conn.commit()
    conn.close()


def get_transactions():
    conn = get_connection()

    cursor = conn.execute("""
        SELECT *
        FROM transactions
        ORDER BY id DESC
    """)

    rows = cursor.fetchall()
    conn.close()

    return rows