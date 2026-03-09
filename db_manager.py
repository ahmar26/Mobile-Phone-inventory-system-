# ==========================================
# KHAN ERP PRO - DATABASE MANAGER v5.0
# Complete DB with ALL tables
# Created by MR AHMED
# ==========================================

import sqlite3
import config
import os

DB_NAME = config.DATABASE_NAME


def _get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.execute("PRAGMA cache_size=10000")
    return conn


def initialize_db():
    conn = _get_connection()
    cursor = conn.cursor()

    # ============ INVENTORY TABLE ============
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS inventory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT DEFAULT 'General',
            vendor TEXT DEFAULT '',
            purchase_price REAL DEFAULT 0,
            selling_price REAL DEFAULT 0,
            stock_quantity INTEGER DEFAULT 0,
            total_added INTEGER DEFAULT 0,
            total_sold INTEGER DEFAULT 0,
            date_added TEXT,
            last_updated TEXT,
            created_at TEXT
        )
    """)

    # ============ SALES TABLE ============
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id INTEGER,
            item_name TEXT,
            quantity INTEGER,
            sale_price REAL,
            purchase_price REAL,
            profit REAL,
            payment_method TEXT DEFAULT 'CASH',
            customer_name TEXT DEFAULT '',
            customer_phone TEXT DEFAULT '',
            notes TEXT DEFAULT '',
            created_at TEXT
        )
    """)

    # ============ VENDORS TABLE ============
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS vendors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            contact TEXT DEFAULT '',
            address TEXT DEFAULT '',
            total_purchase REAL DEFAULT 0,
            created_at TEXT
        )
    """)

    # ============ CUSTOMERS TABLE ============
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            contact TEXT DEFAULT '',
            address TEXT DEFAULT '',
            total_spent REAL DEFAULT 0,
            total_loans REAL DEFAULT 0,
            created_at TEXT
        )
    """)

    # ============ EXPENSES TABLE ============
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category TEXT DEFAULT 'General',
            description TEXT DEFAULT '',
            amount REAL DEFAULT 0,
            payment_method TEXT DEFAULT 'CASH',
            timestamp TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # ============ LOANS TABLE ============
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS loans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            customer_phone TEXT DEFAULT '',
            item_id INTEGER,
            item_name TEXT,
            quantity INTEGER DEFAULT 1,
            sale_price REAL DEFAULT 0,
            total_amount REAL DEFAULT 0,
            amount_paid REAL DEFAULT 0,
            amount_remaining REAL DEFAULT 0,
            status TEXT DEFAULT 'PENDING',
            notes TEXT DEFAULT '',
            loan_date TEXT,
            due_date TEXT DEFAULT '',
            paid_date TEXT DEFAULT '',
            created_at TEXT,
            updated_at TEXT
        )
    """)

    # ============ LOAN PAYMENTS TABLE ============
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS loan_payments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            loan_id INTEGER,
            amount REAL DEFAULT 0,
            payment_method TEXT DEFAULT 'CASH',
            notes TEXT DEFAULT '',
            payment_date TEXT,
            created_at TEXT
        )
    """)

    # ============ ACTIVITY LOG TABLE ============
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS activity_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            action TEXT,
            details TEXT,
            timestamp TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # ============ STOCK HISTORY TABLE ============
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS stock_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id INTEGER,
            item_name TEXT,
            action_type TEXT,
            quantity_change INTEGER,
            old_quantity INTEGER,
            new_quantity INTEGER,
            reference TEXT DEFAULT '',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # ============ DAILY RECORDS TABLE ============
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS daily_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            record_date TEXT UNIQUE,
            items_added INTEGER DEFAULT 0,
            items_sold INTEGER DEFAULT 0,
            total_sales_amount REAL DEFAULT 0,
            total_purchase_amount REAL DEFAULT 0,
            total_profit REAL DEFAULT 0,
            total_expenses REAL DEFAULT 0,
            total_loans_given REAL DEFAULT 0,
            total_loans_received REAL DEFAULT 0,
            cash_sales REAL DEFAULT 0,
            credit_sales REAL DEFAULT 0,
            loan_sales REAL DEFAULT 0,
            stock_added INTEGER DEFAULT 0,
            transactions_count INTEGER DEFAULT 0,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # ============ SAFE ALTER TABLE (Add missing columns) ============
    safe_columns = [
        ("inventory", "total_added", "INTEGER DEFAULT 0"),
        ("inventory", "total_sold", "INTEGER DEFAULT 0"),
        ("inventory", "date_added", "TEXT"),
        ("inventory", "last_updated", "TEXT"),
        ("sales", "payment_method", "TEXT DEFAULT 'CASH'"),
        ("sales", "notes", "TEXT DEFAULT ''"),
        ("customers", "address", "TEXT DEFAULT ''"),
        ("customers", "total_loans", "REAL DEFAULT 0"),
        ("vendors", "address", "TEXT DEFAULT ''"),
        ("vendors", "total_purchase", "REAL DEFAULT 0"),
        ("expenses", "payment_method", "TEXT DEFAULT 'CASH'"),
    ]

    for table, col, col_type in safe_columns:
        try:
            cursor.execute("ALTER TABLE {} ADD COLUMN {} {}".format(table, col, col_type))
        except Exception:
            pass

    conn.commit()
    conn.close()
    print("[DB] Database initialized successfully.")


# Initialize on import
initialize_db()