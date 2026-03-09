# ==========================================
# KHAN ERP PRO - EXPENSES v5.0
# Created by MR AHMED
# ==========================================

import db_manager
import logger
from datetime import datetime, timedelta


def add_expense(category, description, amount, payment_method="CASH"):
    try:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with db_manager._get_connection() as conn:
            conn.execute("""
                INSERT INTO expenses (category, description, amount, payment_method, timestamp)
                VALUES (?, ?, ?, ?, ?)
            """, (category, description, float(amount), payment_method, now))

            # Update daily record
            today = datetime.now().strftime("%Y-%m-%d")
            cur = conn.cursor()
            cur.execute("SELECT id FROM daily_records WHERE record_date=?", (today,))
            row = cur.fetchone()
            if row:
                conn.execute("""
                    UPDATE daily_records SET
                        total_expenses = total_expenses + ?,
                        updated_at = ?
                    WHERE record_date = ?
                """, (float(amount), now, today))
            else:
                conn.execute("""
                    INSERT INTO daily_records
                    (record_date, total_expenses, created_at, updated_at)
                    VALUES (?, ?, ?, ?)
                """, (today, float(amount), now, now))

            conn.commit()
        logger.log_action("ADD_EXPENSE", str(category) + " - Rs." + str(amount))
        return True
    except Exception:
        return False


def get_all_expenses():
    try:
        with db_manager._get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM expenses ORDER BY timestamp DESC")
            return [dict(row) for row in cur.fetchall()]
    except Exception:
        return []


def get_today_expenses():
    try:
        today = datetime.now().strftime("%Y-%m-%d")
        with db_manager._get_connection() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT * FROM expenses WHERE timestamp LIKE ? ORDER BY timestamp DESC",
                (today + "%",)
            )
            return [dict(row) for row in cur.fetchall()]
    except Exception:
        return []


def get_expenses_by_date(start, end):
    try:
        with db_manager._get_connection() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT * FROM expenses
                WHERE timestamp BETWEEN ? AND ?
                ORDER BY timestamp DESC
            """, (start, end + " 23:59:59"))
            return [dict(row) for row in cur.fetchall()]
    except Exception:
        return []


def delete_expense(expense_id):
    try:
        with db_manager._get_connection() as conn:
            conn.execute("DELETE FROM expenses WHERE id=?", (expense_id,))
            conn.commit()
        return True
    except Exception:
        return False


def total_expenses():
    try:
        with db_manager._get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT COALESCE(SUM(amount),0) as total FROM expenses")
            return cur.fetchone()["total"] or 0
    except Exception:
        return 0


def today_total_expenses():
    try:
        today = datetime.now().strftime("%Y-%m-%d")
        with db_manager._get_connection() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT COALESCE(SUM(amount),0) as total FROM expenses WHERE timestamp LIKE ?",
                (today + "%",)
            )
            return cur.fetchone()["total"] or 0
    except Exception:
        return 0


def expenses_by_category():
    try:
        with db_manager._get_connection() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT category, SUM(amount) as total, COUNT(*) as count
                FROM expenses GROUP BY category ORDER BY total DESC
            """)
            return [dict(row) for row in cur.fetchall()]
    except Exception:
        return []


def get_daily_expense_report(days=30):
    try:
        with db_manager._get_connection() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT DATE(timestamp) as expense_date,
                    COUNT(*) as count,
                    COALESCE(SUM(amount), 0) as total
                FROM expenses
                GROUP BY DATE(timestamp)
                ORDER BY expense_date DESC LIMIT ?
            """, (days,))
            return [dict(row) for row in cur.fetchall()]
    except Exception:
        return []


def get_monthly_expense_report(months=12):
    try:
        with db_manager._get_connection() as conn:
            cur = conn.cursor()
            cur.execute("""
                SELECT strftime('%Y-%m', timestamp) as month,
                    COUNT(*) as count,
                    COALESCE(SUM(amount), 0) as total
                FROM expenses
                GROUP BY strftime('%Y-%m', timestamp)
                ORDER BY month DESC LIMIT ?
            """, (months,))
            return [dict(row) for row in cur.fetchall()]
    except Exception:
        return []