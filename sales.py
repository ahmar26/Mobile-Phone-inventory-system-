# ==========================================
# KHAN ERP PRO - SALES MODULE v5.0
# With Payment Methods (Cash/Credit/Loan)
# Daily/Weekly/Monthly Reports
# Created by MR AHMED
# ==========================================

import sqlite3
from datetime import datetime, timedelta
import inventory
import config

DB_NAME = config.DATABASE_NAME


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def sell_item(item_id, quantity, sale_price, customer_name="",
              customer_phone="", payment_method="CASH", notes=""):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        today = datetime.now().strftime("%Y-%m-%d")

        item = inventory.get_item_by_id(item_id)
        if not item:
            conn.close()
            return "Item not found"

        current_stock = item["stock_quantity"]
        quantity = int(quantity)
        sale_price = float(sale_price)

        if quantity > current_stock:
            conn.close()
            return "Not enough stock. Available: " + str(current_stock)

        if quantity <= 0:
            conn.close()
            return "Quantity must be greater than 0"

        purchase_price = float(item["purchase_price"])
        profit = (sale_price - purchase_price) * quantity
        total_amount = sale_price * quantity

        # Validate payment method
        if payment_method not in ("CASH", "CREDIT", "LOAN", "ONLINE", "CHEQUE"):
            payment_method = "CASH"

        # Insert sale
        cursor.execute("""
            INSERT INTO sales
            (item_id, item_name, quantity, sale_price,
             purchase_price, profit, payment_method,
             customer_name, customer_phone, notes, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            item_id, item["name"], quantity,
            sale_price, purchase_price, profit,
            payment_method,
            customer_name, customer_phone, notes, now
        ))

        # Update inventory
        new_stock = current_stock - quantity
        total_sold = (item.get("total_sold") or 0) + quantity
        cursor.execute("""
            UPDATE inventory SET stock_quantity=?, total_sold=?, last_updated=?
            WHERE id=?
        """, (new_stock, total_sold, now, item_id))

        # Record stock history
        cursor.execute("""
            INSERT INTO stock_history
            (item_id, item_name, action_type, quantity_change,
             old_quantity, new_quantity, reference, created_at)
            VALUES (?, ?, 'SOLD', ?, ?, ?, ?, ?)
        """, (item_id, item["name"], -quantity, current_stock,
              new_stock, payment_method + " sale", now))

        # Update daily record
        _update_daily_record_sale(cursor, quantity, total_amount, profit, payment_method)

        conn.commit()
        conn.close()
        return True

    except Exception as e:
        return str(e)


def _update_daily_record_sale(cursor, qty, amount, profit, payment_method):
    today = datetime.now().strftime("%Y-%m-%d")
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute("SELECT id FROM daily_records WHERE record_date=?", (today,))
    row = cursor.fetchone()

    cash_add = amount if payment_method == "CASH" else 0
    credit_add = amount if payment_method == "CREDIT" else 0
    loan_add = amount if payment_method == "LOAN" else 0

    if row:
        cursor.execute("""
            UPDATE daily_records SET
                items_sold = items_sold + ?,
                total_sales_amount = total_sales_amount + ?,
                total_profit = total_profit + ?,
                cash_sales = cash_sales + ?,
                credit_sales = credit_sales + ?,
                loan_sales = loan_sales + ?,
                transactions_count = transactions_count + 1,
                updated_at = ?
            WHERE record_date = ?
        """, (qty, amount, profit, cash_add, credit_add, loan_add, now, today))
    else:
        cursor.execute("""
            INSERT INTO daily_records
            (record_date, items_sold, total_sales_amount, total_profit,
             cash_sales, credit_sales, loan_sales, transactions_count,
             created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, 1, ?, ?)
        """, (today, qty, amount, profit, cash_add, credit_add, loan_add, now, now))


def get_all_sales():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM sales ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def search_sales(keyword):
    conn = get_connection()
    cursor = conn.cursor()
    value = "%" + str(keyword) + "%"
    cursor.execute("""
        SELECT * FROM sales
        WHERE item_name LIKE ? OR customer_name LIKE ?
        OR customer_phone LIKE ? OR payment_method LIKE ?
        ORDER BY id DESC
    """, (value, value, value, value))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_sales_by_date(start_date, end_date):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM sales
        WHERE created_at BETWEEN ? AND ?
        ORDER BY created_at DESC
    """, (start_date, end_date + " 23:59:59"))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_today_sales():
    today = datetime.now().strftime("%Y-%m-%d")
    return get_sales_by_date(today, today)


def get_week_sales():
    today = datetime.now()
    week_start = (today - timedelta(days=today.weekday())).strftime("%Y-%m-%d")
    return get_sales_by_date(week_start, today.strftime("%Y-%m-%d"))


def get_month_sales():
    today = datetime.now()
    month_start = today.replace(day=1).strftime("%Y-%m-%d")
    return get_sales_by_date(month_start, today.strftime("%Y-%m-%d"))


def get_sales_summary():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            COALESCE(SUM(quantity), 0) as total_qty,
            COALESCE(SUM(sale_price * quantity), 0) as total_sales,
            COALESCE(SUM(profit), 0) as total_profit
        FROM sales
    """)
    row = cursor.fetchone()
    conn.close()
    return {
        "total_qty": row["total_qty"] or 0,
        "total_sales": round(row["total_sales"] or 0, 2),
        "total_profit": round(row["total_profit"] or 0, 2)
    }


def get_today_summary():
    today = datetime.now().strftime("%Y-%m-%d")
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            COALESCE(SUM(quantity), 0) as total_qty,
            COALESCE(SUM(sale_price * quantity), 0) as total_sales,
            COALESCE(SUM(profit), 0) as total_profit
        FROM sales WHERE created_at LIKE ?
    """, (today + "%",))
    row = cursor.fetchone()
    conn.close()
    return {
        "total_qty": row["total_qty"] or 0,
        "total_sales": round(row["total_sales"] or 0, 2),
        "total_profit": round(row["total_profit"] or 0, 2)
    }


def get_week_summary():
    today = datetime.now()
    week_start = (today - timedelta(days=today.weekday())).strftime("%Y-%m-%d")
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            COALESCE(SUM(quantity), 0) as total_qty,
            COALESCE(SUM(sale_price * quantity), 0) as total_sales,
            COALESCE(SUM(profit), 0) as total_profit
        FROM sales WHERE created_at BETWEEN ? AND ?
    """, (week_start, today.strftime("%Y-%m-%d") + " 23:59:59"))
    row = cursor.fetchone()
    conn.close()
    return {
        "total_qty": row["total_qty"] or 0,
        "total_sales": round(row["total_sales"] or 0, 2),
        "total_profit": round(row["total_profit"] or 0, 2)
    }


def get_month_summary():
    today = datetime.now()
    month_start = today.replace(day=1).strftime("%Y-%m-%d")
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            COALESCE(SUM(quantity), 0) as total_qty,
            COALESCE(SUM(sale_price * quantity), 0) as total_sales,
            COALESCE(SUM(profit), 0) as total_profit
        FROM sales WHERE created_at BETWEEN ? AND ?
    """, (month_start, today.strftime("%Y-%m-%d") + " 23:59:59"))
    row = cursor.fetchone()
    conn.close()
    return {
        "total_qty": row["total_qty"] or 0,
        "total_sales": round(row["total_sales"] or 0, 2),
        "total_profit": round(row["total_profit"] or 0, 2)
    }


def get_payment_method_summary():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT payment_method,
            COUNT(*) as count,
            COALESCE(SUM(quantity), 0) as total_qty,
            COALESCE(SUM(sale_price * quantity), 0) as total_amount,
            COALESCE(SUM(profit), 0) as total_profit
        FROM sales GROUP BY payment_method ORDER BY total_amount DESC
    """)
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_today_payment_summary():
    today = datetime.now().strftime("%Y-%m-%d")
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT payment_method,
            COUNT(*) as count,
            COALESCE(SUM(quantity), 0) as total_qty,
            COALESCE(SUM(sale_price * quantity), 0) as total_amount,
            COALESCE(SUM(profit), 0) as total_profit
        FROM sales WHERE created_at LIKE ?
        GROUP BY payment_method ORDER BY total_amount DESC
    """, (today + "%",))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_top_selling_items(limit=10):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            item_name,
            SUM(quantity) as total_sold,
            SUM(sale_price * quantity) as total_revenue,
            SUM(profit) as total_profit
        FROM sales GROUP BY item_name
        ORDER BY total_sold DESC LIMIT ?
    """, (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_sales_by_item(item_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM sales WHERE item_id=? ORDER BY created_at DESC",
        (item_id,)
    )
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_top_customers(limit=10):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            customer_name, customer_phone,
            COUNT(*) as total_orders,
            SUM(quantity) as total_items,
            SUM(sale_price * quantity) as total_spent
        FROM sales WHERE customer_name != ''
        GROUP BY customer_name
        ORDER BY total_spent DESC LIMIT ?
    """, (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def delete_sale(sale_id):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        cursor.execute("SELECT * FROM sales WHERE id=?", (sale_id,))
        sale = cursor.fetchone()
        if sale:
            # Restore stock
            cursor.execute("""
                UPDATE inventory SET stock_quantity = stock_quantity + ?
                WHERE id = ?
            """, (sale["quantity"], sale["item_id"]))

            # Record stock history
            cursor.execute("""
                INSERT INTO stock_history
                (item_id, item_name, action_type, quantity_change,
                 old_quantity, new_quantity, reference, created_at)
                VALUES (?, ?, 'RETURN', ?, 0, 0, 'Sale reversed #{}', ?)
            """.format(sale_id), (
                sale["item_id"], sale["item_name"],
                sale["quantity"], now
            ))

            cursor.execute("DELETE FROM sales WHERE id=?", (sale_id,))
            conn.commit()
        conn.close()
        return True
    except Exception as e:
        return str(e)


def get_profit_analysis():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            COALESCE(SUM(CASE WHEN profit > 0 THEN profit ELSE 0 END), 0) as total_gain,
            COALESCE(SUM(CASE WHEN profit < 0 THEN profit ELSE 0 END), 0) as total_loss,
            COALESCE(SUM(profit), 0) as net_profit,
            COALESCE(AVG(profit), 0) as avg_profit_per_sale,
            COUNT(*) as total_transactions
        FROM sales
    """)
    row = cursor.fetchone()
    conn.close()
    return {
        "total_gain": round(row["total_gain"] or 0, 2),
        "total_loss": round(row["total_loss"] or 0, 2),
        "net_profit": round(row["net_profit"] or 0, 2),
        "avg_profit_per_sale": round(row["avg_profit_per_sale"] or 0, 2),
        "total_transactions": row["total_transactions"] or 0
    }


def get_daily_report(days=30):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            DATE(created_at) as sale_date,
            COUNT(*) as total_transactions,
            COALESCE(SUM(quantity), 0) as total_qty,
            COALESCE(SUM(sale_price * quantity), 0) as total_sales,
            COALESCE(SUM(profit), 0) as total_profit,
            COALESCE(SUM(CASE WHEN payment_method='CASH' THEN sale_price*quantity ELSE 0 END), 0) as cash_total,
            COALESCE(SUM(CASE WHEN payment_method='CREDIT' THEN sale_price*quantity ELSE 0 END), 0) as credit_total,
            COALESCE(SUM(CASE WHEN payment_method='LOAN' THEN sale_price*quantity ELSE 0 END), 0) as loan_total
        FROM sales
        GROUP BY DATE(created_at)
        ORDER BY sale_date DESC
        LIMIT ?
    """, (days,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_weekly_report(weeks=12):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            strftime('%Y-W%W', created_at) as week,
            COUNT(*) as total_transactions,
            COALESCE(SUM(quantity), 0) as total_qty,
            COALESCE(SUM(sale_price * quantity), 0) as total_sales,
            COALESCE(SUM(profit), 0) as total_profit
        FROM sales
        GROUP BY strftime('%Y-W%W', created_at)
        ORDER BY week DESC LIMIT ?
    """, (weeks,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_monthly_report(months=12):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            strftime('%Y-%m', created_at) as month,
            COUNT(*) as total_transactions,
            COALESCE(SUM(quantity), 0) as total_qty,
            COALESCE(SUM(sale_price * quantity), 0) as total_sales,
            COALESCE(SUM(profit), 0) as total_profit
        FROM sales
        GROUP BY strftime('%Y-%m', created_at)
        ORDER BY month DESC LIMIT ?
    """, (months,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_item_daily_report(item_id, days=30):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            DATE(created_at) as sale_date,
            SUM(quantity) as total_qty,
            SUM(sale_price * quantity) as total_sales,
            SUM(profit) as total_profit
        FROM sales WHERE item_id=?
        GROUP BY DATE(created_at)
        ORDER BY sale_date DESC LIMIT ?
    """, (item_id, days))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_daily_records(limit=30):
    """Get comprehensive daily records"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM daily_records ORDER BY record_date DESC LIMIT ?",
        (limit,)
    )
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]