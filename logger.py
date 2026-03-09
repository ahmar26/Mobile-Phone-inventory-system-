# ==========================================
# KHAN ERP PRO - LOGGER v5.0
# Complete Activity Logging System
# Created by MR AHMED
# ==========================================

import db_manager
from datetime import datetime
import config


def log_action(action, details=""):
    try:
        with db_manager._get_connection() as conn:
            conn.execute("""
                INSERT INTO activity_log (action, details, timestamp)
                VALUES (?, ?, ?)
            """, (
                str(action),
                str(details),
                datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            ))
            conn.commit()
    except Exception:
        pass


def get_logs(limit=200):
    try:
        with db_manager._get_connection() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT * FROM activity_log ORDER BY id DESC LIMIT ?",
                (limit,)
            )
            return [dict(row) for row in cur.fetchall()]
    except Exception:
        return []


def get_logs_by_action(action, limit=100):
    try:
        with db_manager._get_connection() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT * FROM activity_log WHERE action LIKE ? ORDER BY id DESC LIMIT ?",
                ("%" + str(action) + "%", limit)
            )
            return [dict(row) for row in cur.fetchall()]
    except Exception:
        return []


def get_logs_by_date(date_str, limit=500):
    try:
        with db_manager._get_connection() as conn:
            cur = conn.cursor()
            cur.execute(
                "SELECT * FROM activity_log WHERE timestamp LIKE ? ORDER BY id DESC LIMIT ?",
                (date_str + "%", limit)
            )
            return [dict(row) for row in cur.fetchall()]
    except Exception:
        return []


def get_today_logs():
    today = datetime.now().strftime("%Y-%m-%d")
    return get_logs_by_date(today, 500)


def search_logs(keyword, limit=200):
    try:
        with db_manager._get_connection() as conn:
            cur = conn.cursor()
            value = "%" + str(keyword) + "%"
            cur.execute("""
                SELECT * FROM activity_log
                WHERE action LIKE ? OR details LIKE ?
                ORDER BY id DESC LIMIT ?
            """, (value, value, limit))
            return [dict(row) for row in cur.fetchall()]
    except Exception:
        return []


def get_log_count():
    try:
        with db_manager._get_connection() as conn:
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) as total FROM activity_log")
            return cur.fetchone()["total"] or 0
    except Exception:
        return 0


def clear_logs():
    try:
        with db_manager._get_connection() as conn:
            conn.execute("DELETE FROM activity_log")
            conn.commit()
        return True
    except Exception:
        return False


def clear_old_logs(keep_days=30):
    try:
        from datetime import timedelta
        cutoff = (datetime.now() - timedelta(days=keep_days)).strftime("%Y-%m-%d")
        with db_manager._get_connection() as conn:
            conn.execute(
                "DELETE FROM activity_log WHERE timestamp < ?",
                (cutoff,)
            )
            conn.commit()
        return True
    except Exception:
        return False