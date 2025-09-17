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

    # Suppliers Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS suppliers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            contact TEXT,
            address TEXT,
            phone TEXT,
            email TEXT
        )
    """)

    # Customers Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            contact TEXT,
            address TEXT,
            phone TEXT,
            email TEXT
        )
    """)

    # Purchase Orders Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS purchase_orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            supplier_id INTEGER,
            customer_id INTEGER,
            employee_id INTEGER,
            date TEXT,
            due_date TEXT,
            warehouse TEXT,
            currency TEXT,
            transaction_type TEXT,
            items TEXT,
            total REAL,
            status TEXT,
            payment_status TEXT DEFAULT 'Unpaid',
            notes TEXT,
            FOREIGN KEY (supplier_id) REFERENCES suppliers (id),
            FOREIGN KEY (customer_id) REFERENCES customers (id),
            FOREIGN KEY (employee_id) REFERENCES users (id)
        )
    """)

    # Purchase Order Items Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS purchase_order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER,
            item_id INTEGER,
            qty_ordered INTEGER,
            qty_received INTEGER DEFAULT 0,
            unit_cost REAL,
            tax REAL DEFAULT 0,
            discount REAL DEFAULT 0,
            FOREIGN KEY (order_id) REFERENCES purchase_orders (id),
            FOREIGN KEY (item_id) REFERENCES items (id)
        )
    """)

    # Purchase Payments Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS purchase_payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER,
            amount REAL,
            method TEXT,
            date TEXT,
            reference TEXT,
            notes TEXT,
            FOREIGN KEY (order_id) REFERENCES purchase_orders (id)
        )
    """)

    # Add new columns to existing purchase_orders if they don't exist
    try:
        cursor.execute("ALTER TABLE purchase_orders ADD COLUMN employee_id INTEGER REFERENCES users (id)")
    except Exception:
        pass
    try:
        cursor.execute("ALTER TABLE purchase_orders ADD COLUMN due_date TEXT")
    except Exception:
        pass
    try:
        cursor.execute("ALTER TABLE purchase_orders ADD COLUMN warehouse TEXT")
    except Exception:
        pass
    try:
        cursor.execute("ALTER TABLE purchase_orders ADD COLUMN currency TEXT")
    except Exception:
        pass
    try:
        cursor.execute("ALTER TABLE purchase_orders ADD COLUMN transaction_type TEXT")
    except Exception:
        pass
    try:
        cursor.execute("ALTER TABLE purchase_orders ADD COLUMN payment_status TEXT DEFAULT 'Unpaid'")
    except Exception:
        pass
    try:
        cursor.execute("ALTER TABLE purchase_orders ADD COLUMN notes TEXT")
    except Exception:
        pass

    conn.commit()
    conn.close()
