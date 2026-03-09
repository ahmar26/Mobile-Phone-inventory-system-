# ==========================================
# KHAN ERP PRO - CUSTOMERS v5.0
# Created by MR AHMED
# ==========================================

import db_manager
from datetime import datetime


def add_customer(name, contact, address=""):
    try:
        with db_manager._get_connection() as conn:
            conn.execute("""
                INSERT INTO customers (name, contact, address, total_spent, total_loans, created_at)
                VALUES (?, ?, ?, 0, 0, ?)
            """, (name, contact, address, datetime.now().isoformat()))
            conn.commit()
        return True
    except Exception:
        return False


def get_all_customers():
    try:
        with db_manager._get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM customers ORDER BY id DESC")
            return [dict(row) for row in cur.fetchall()]
    except Exception:
        return []


def get_customer_by_id(customer_id):
    try:
        with db_manager._get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM customers WHERE id=?", (customer_id,))
            row = cur.fetchone()
            return dict(row) if row else None
    except Exception:
        return None


def update_customer(customer_id, name, contact, address=""):
    try:
        with db_manager._get_connection() as conn:
            conn.execute("""
                UPDATE customers SET name=?, contact=?, address=? WHERE id=?
            """, (name, contact, address, customer_id))
            conn.commit()
        return True
    except Exception:
        return False


def delete_customer(customer_id):
    try:
        with db_manager._get_connection() as conn:
            conn.execute("DELETE FROM customers WHERE id=?", (customer_id,))
            conn.commit()
        return True
    except Exception:
        return False


def search_customers(keyword):
    try:
        with db_manager._get_connection() as conn:
            cur = conn.cursor()
            value = "%" + str(keyword) + "%"
            cur.execute("""
                SELECT * FROM customers
                WHERE name LIKE ? OR contact LIKE ?
                ORDER BY id DESC
            """, (value, value))
            return [dict(row) for row in cur.fetchall()]
    except Exception:
        return []