# ==========================================
# KHAN ERP PRO - VENDORS v5.0
# Created by MR AHMED
# ==========================================

import db_manager
from datetime import datetime


def add_vendor(name, contact, address=""):
    try:
        with db_manager._get_connection() as conn:
            conn.execute("""
                INSERT INTO vendors (name, contact, address, total_purchase, created_at)
                VALUES (?, ?, ?, 0, ?)
            """, (name, contact, address, datetime.now().isoformat()))
            conn.commit()
        return True
    except Exception:
        return False


def get_all_vendors():
    try:
        with db_manager._get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM vendors ORDER BY id DESC")
            return [dict(row) for row in cur.fetchall()]
    except Exception:
        return []


def get_vendor_by_id(vendor_id):
    try:
        with db_manager._get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM vendors WHERE id=?", (vendor_id,))
            row = cur.fetchone()
            return dict(row) if row else None
    except Exception:
        return None


def update_vendor(vendor_id, name, contact, address=""):
    try:
        with db_manager._get_connection() as conn:
            conn.execute("""
                UPDATE vendors SET name=?, contact=?, address=? WHERE id=?
            """, (name, contact, address, vendor_id))
            conn.commit()
        return True
    except Exception:
        return False


def delete_vendor(vendor_id):
    try:
        with db_manager._get_connection() as conn:
            conn.execute("DELETE FROM vendors WHERE id=?", (vendor_id,))
            conn.commit()
        return True
    except Exception:
        return False