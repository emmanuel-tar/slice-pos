# database/db_connection.py
import sys
import os
import sqlite3
# database/db_connection.py
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # Add project root to path

from config import DB_PATH  # ✅ This now works


def connect():
    return sqlite3.connect(DB_PATH)

def create_tables():
    conn = connect()
    cursor = conn.cursor()

    # Users Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT,
            role TEXT
        )
    """)

    # Items Table (add barcode column)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            barcode TEXT,
            category TEXT,
            price REAL,
            stock INTEGER
        )
    """)
    # Add barcode column if missing (for existing DBs)
    try:
        cursor.execute("ALTER TABLE items ADD COLUMN barcode TEXT")
    except Exception:
        pass

    # Transactions Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            cashier TEXT,
            items TEXT,
            total REAL,
            tax REAL,
            discount REAL,
            payment_type TEXT
        )
    """)

    conn.commit()
    conn.close()
