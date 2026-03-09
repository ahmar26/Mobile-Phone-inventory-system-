# ==========================================
# KHAN ERP PRO - LOAN / CREDIT MANAGEMENT v5.0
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


def create_loan(item_id, quantity, sale_price, customer_name,
                customer_phone="", amount_paid=0, due_date="", notes=""):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        item = inventory.get_item_by_id(item_id)
        if not item:
            conn.close()
            return "Item not found"

        current_stock = item["stock_quantity"]
        quantity = int(quantity)
        sale_price = float(sale_price)
        amount_paid = float(amount_paid)

        if quantity > current_stock:
            conn.close()
            return "Not enough stock. Available: " + str(current_stock)
        if quantity <= 0:
            conn.close()
            return "Quantity must be > 0"

        total_amount = sale_price * quantity
        amount_remaining = total_amount - amount_paid

        if amount_remaining <= 0:
            status = "PAID"
            amount_remaining = 0
        elif amount_paid > 0:
            status = "PARTIAL"
        else:
            status = "PENDING"

        cursor.execute("""
            INSERT INTO loans
            (customer_name, customer_phone, item_id, item_name,
             quantity, sale_price, total_amount, amount_paid,
             amount_remaining, status, notes, loan_date,
             due_date, paid_date, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            customer_name.strip(), customer_phone.strip(),
            item_id, item["name"], quantity, sale_price,
            total_amount, amount_paid, amount_remaining, status,
            notes.strip(), now,
            due_date if due_date else "",
            now if status == "PAID" else "",
            now, now
        ))

        # Update inventory
        new_stock = current_stock - quantity
        total_sold = (item.get("total_sold") or 0) + quantity
        cursor.execute("""
            UPDATE inventory SET stock_quantity=?, total_sold=?, last_updated=?
            WHERE id=?
        """, (new_stock, total_sold, now, item_id))

        # Stock history
        cursor.execute("""
            INSERT INTO stock_history
            (item_id, item_name, action_type, quantity_change,
             old_quantity, new_quantity, reference, created_at)
            VALUES (?, ?, 'LOAN', ?, ?, ?, ?, ?)
        """, (item_id, item["name"], -quantity, current_stock,
              new_stock, "Loan to " + customer_name, now))

        loan_id = cursor.lastrowid

        if amount_paid > 0:
            cursor.execute("""
                INSERT INTO loan_payments
                (loan_id, amount, payment_method, notes, payment_date, created_at)
                VALUES (?, ?, 'CASH', 'Initial payment', ?, ?)
            """, (loan_id, amount_paid, now, now))

        # Update daily record
        today = datetime.now().strftime("%Y-%m-%d")
        cursor.execute("SELECT id FROM daily_records WHERE record_date=?", (today,))
        row = cursor.fetchone()
        if row:
            cursor.execute("""
                UPDATE daily_records SET
                    total_loans_given = total_loans_given + ?,
                    loan_sales = loan_sales + ?,
                    items_sold = items_sold + ?,
                    transactions_count = transactions_count + 1,
                    updated_at = ?
                WHERE record_date = ?
            """, (total_amount, total_amount, quantity, now, today))
        else:
            cursor.execute("""
                INSERT INTO daily_records
                (record_date, total_loans_given, loan_sales, items_sold,
                 transactions_count, created_at, updated_at)
                VALUES (?, ?, ?, ?, 1, ?, ?)
            """, (today, total_amount, total_amount, quantity, now, now))

        conn.commit()
        conn.close()
        return True
    except Exception as e:
        return str(e)


def make_payment(loan_id, amount, payment_method="CASH", notes=""):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        cursor.execute("SELECT * FROM loans WHERE id=?", (loan_id,))
        loan = cursor.fetchone()
        if not loan:
            conn.close()
            return "Loan not found"
        if loan["status"] == "PAID":
            conn.close()
            return "Already fully paid"

        amount = float(amount)
        if amount <= 0:
            conn.close()
            return "Amount must be > 0"

        new_paid = float(loan["amount_paid"]) + amount
        new_remaining = float(loan["total_amount"]) - new_paid

        if new_remaining <= 0:
            new_remaining = 0
            status = "PAID"
            paid_date = now
        else:
            status = "PARTIAL"
            paid_date = ""

        cursor.execute("""
            UPDATE loans SET amount_paid=?, amount_remaining=?,
            status=?, paid_date=?, updated_at=? WHERE id=?
        """, (new_paid, new_remaining, status, paid_date, now, loan_id))

        cursor.execute("""
            INSERT INTO loan_payments
            (loan_id, amount, payment_method, notes, payment_date, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (loan_id, amount, payment_method, notes.strip(), now, now))

        # Update daily record for loan received
        today = datetime.now().strftime("%Y-%m-%d")
        cursor.execute("SELECT id FROM daily_records WHERE record_date=?", (today,))
        row = cursor.fetchone()
        if row:
            cursor.execute("""
                UPDATE daily_records SET
                    total_loans_received = total_loans_received + ?,
                    updated_at = ?
                WHERE record_date = ?
            """, (amount, now, today))

        conn.commit()
        conn.close()
        return True
    except Exception as e:
        return str(e)


def get_all_loans(status_filter=""):
    conn = get_connection()
    cursor = conn.cursor()
    if status_filter and status_filter != "ALL":
        cursor.execute(
            "SELECT * FROM loans WHERE status=? ORDER BY created_at DESC",
            (status_filter,)
        )
    else:
        cursor.execute("SELECT * FROM loans ORDER BY created_at DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_loan_by_id(loan_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM loans WHERE id=?", (loan_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def get_loan_payments(loan_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM loan_payments WHERE loan_id=? ORDER BY payment_date DESC",
        (loan_id,)
    )
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def search_loans(keyword):
    conn = get_connection()
    cursor = conn.cursor()
    value = "%" + str(keyword) + "%"
    cursor.execute("""
        SELECT * FROM loans
        WHERE customer_name LIKE ? OR customer_phone LIKE ?
        OR item_name LIKE ? OR notes LIKE ?
        ORDER BY created_at DESC
    """, (value, value, value, value))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_overdue_loans():
    conn = get_connection()
    cursor = conn.cursor()
    today = datetime.now().strftime("%Y-%m-%d")
    cursor.execute("""
        SELECT * FROM loans
        WHERE status != 'PAID' AND due_date != '' AND due_date < ?
        ORDER BY due_date ASC
    """, (today,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_loan_summary():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) as t FROM loans")
    total_loans = cursor.fetchone()["t"] or 0

    cursor.execute("SELECT COUNT(*) as t FROM loans WHERE status='PENDING'")
    pending_count = cursor.fetchone()["t"] or 0

    cursor.execute("SELECT COUNT(*) as t FROM loans WHERE status='PARTIAL'")
    partial_count = cursor.fetchone()["t"] or 0

    cursor.execute("SELECT COUNT(*) as t FROM loans WHERE status='PAID'")
    paid_count = cursor.fetchone()["t"] or 0

    cursor.execute("SELECT COALESCE(SUM(total_amount),0) as t FROM loans")
    total_loan_amount = cursor.fetchone()["t"] or 0

    cursor.execute("SELECT COALESCE(SUM(amount_paid),0) as t FROM loans")
    total_recovered = cursor.fetchone()["t"] or 0

    cursor.execute(
        "SELECT COALESCE(SUM(amount_remaining),0) as t FROM loans WHERE status!='PAID'"
    )
    total_remaining = cursor.fetchone()["t"] or 0

    today = datetime.now().strftime("%Y-%m-%d")
    cursor.execute(
        "SELECT COUNT(*) as t FROM loans WHERE status!='PAID' AND due_date!='' AND due_date<?",
        (today,)
    )
    overdue_count = cursor.fetchone()["t"] or 0

    cursor.execute(
        "SELECT COALESCE(SUM(amount_remaining),0) as t FROM loans WHERE status!='PAID' AND due_date!='' AND due_date<?",
        (today,)
    )
    overdue_amount = cursor.fetchone()["t"] or 0

    conn.close()
    return {
        "total_loans": total_loans,
        "pending_count": pending_count,
        "partial_count": partial_count,
        "paid_count": paid_count,
        "total_loan_amount": round(total_loan_amount, 2),
        "total_recovered": round(total_recovered, 2),
        "total_remaining": round(total_remaining, 2),
        "overdue_count": overdue_count,
        "overdue_amount": round(overdue_amount, 2),
        "recovery_rate": round(
            (total_recovered / total_loan_amount * 100) if total_loan_amount > 0 else 0, 1
        )
    }


def get_customer_loan_summary():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT customer_name, customer_phone,
            COUNT(*) as total_loans,
            COALESCE(SUM(total_amount),0) as total_amount,
            COALESCE(SUM(amount_paid),0) as total_paid,
            COALESCE(SUM(amount_remaining),0) as total_remaining,
            SUM(CASE WHEN status='PENDING' THEN 1 ELSE 0 END) as pending,
            SUM(CASE WHEN status='PARTIAL' THEN 1 ELSE 0 END) as partial,
            SUM(CASE WHEN status='PAID' THEN 1 ELSE 0 END) as paid
        FROM loans GROUP BY customer_name
        ORDER BY total_remaining DESC
    """)
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def delete_loan(loan_id):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM loans WHERE id=?", (loan_id,))
        loan = cursor.fetchone()
        if loan:
            if loan["item_id"]:
                cursor.execute("""
                    UPDATE inventory SET stock_quantity=stock_quantity+?
                    WHERE id=?
                """, (loan["quantity"], loan["item_id"]))
            cursor.execute("DELETE FROM loan_payments WHERE loan_id=?", (loan_id,))
            cursor.execute("DELETE FROM loans WHERE id=?", (loan_id,))
            conn.commit()
        conn.close()
        return True
    except Exception as e:
        return str(e)


def mark_as_paid(loan_id):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        cursor.execute("SELECT * FROM loans WHERE id=?", (loan_id,))
        loan = cursor.fetchone()
        if not loan:
            conn.close()
            return "Loan not found"

        remaining = float(loan["amount_remaining"])

        cursor.execute("""
            UPDATE loans SET amount_paid=total_amount, amount_remaining=0,
            status='PAID', paid_date=?, updated_at=? WHERE id=?
        """, (now, now, loan_id))

        if remaining > 0:
            cursor.execute("""
                INSERT INTO loan_payments
                (loan_id, amount, payment_method, notes, payment_date, created_at)
                VALUES (?, ?, 'CASH', 'Marked fully paid', ?, ?)
            """, (loan_id, remaining, now, now))

        conn.commit()
        conn.close()
        return True
    except Exception as e:
        return str(e)


def get_all_payments(limit=100):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT lp.*, l.customer_name, l.customer_phone, l.item_name
        FROM loan_payments lp JOIN loans l ON lp.loan_id = l.id
        ORDER BY lp.payment_date DESC LIMIT ?
    """, (limit,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]