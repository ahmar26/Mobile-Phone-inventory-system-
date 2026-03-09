# ==========================================
# KHAN ERP PRO - INVENTORY MODULE v5.0
# Complete with stock history & daily tracking
# Created by MR AHMED
# ==========================================

import sqlite3
from datetime import datetime
import config

DB_NAME = config.DATABASE_NAME


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def add_item(name, category, vendor, qty, purchase, selling):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        qty = int(qty) if qty else 0
        purchase = float(purchase) if purchase else 0
        selling = float(selling) if selling else 0

        cursor.execute("""
            INSERT INTO inventory
            (name, category, vendor, purchase_price, selling_price,
             stock_quantity, total_added, total_sold,
             date_added, last_updated, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, 0, ?, ?, ?)
        """, (
            str(name).strip(),
            str(category).strip() if category else "General",
            str(vendor).strip() if vendor else "",
            purchase, selling, qty, qty, now, now, now
        ))

        item_id = cursor.lastrowid

        # Record stock history
        if qty > 0:
            cursor.execute("""
                INSERT INTO stock_history
                (item_id, item_name, action_type, quantity_change,
                 old_quantity, new_quantity, reference, created_at)
                VALUES (?, ?, 'ADDED', ?, 0, ?, 'Initial stock', ?)
            """, (item_id, str(name).strip(), qty, qty, now))

        # Update daily record
        _update_daily_record_add(cursor, qty, purchase * qty)

        conn.commit()
        conn.close()
        return True
    except Exception as e:
        return str(e)


def get_all_items():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM inventory ORDER BY id DESC")
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def search_items(keyword):
    conn = get_connection()
    cursor = conn.cursor()
    value = "%" + str(keyword) + "%"
    cursor.execute("""
        SELECT * FROM inventory
        WHERE name LIKE ? OR category LIKE ? OR vendor LIKE ?
        ORDER BY id DESC
    """, (value, value, value))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def search_by_category(category):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM inventory WHERE category LIKE ? ORDER BY name",
        ("%" + str(category) + "%",)
    )
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def search_by_vendor(vendor):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM inventory WHERE vendor LIKE ? ORDER BY name",
        ("%" + str(vendor) + "%",)
    )
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def update_item(item_id, name, category, vendor, purchase, selling):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute("""
            UPDATE inventory
            SET name=?, category=?, vendor=?, purchase_price=?,
                selling_price=?, last_updated=?
            WHERE id=?
        """, (name, category, vendor, float(purchase), float(selling), now, item_id))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        return str(e)


def update_quantity(item_id, add_qty):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        add_qty = int(add_qty)

        cursor.execute(
            "SELECT * FROM inventory WHERE id=?", (item_id,)
        )
        row = cursor.fetchone()
        if row:
            old_qty = row["stock_quantity"]
            new_qty = old_qty + add_qty
            total_added = (row["total_added"] or 0) + add_qty

            cursor.execute(
                "UPDATE inventory SET stock_quantity=?, total_added=?, last_updated=? WHERE id=?",
                (new_qty, total_added, now, item_id)
            )

            # Record stock history
            cursor.execute("""
                INSERT INTO stock_history
                (item_id, item_name, action_type, quantity_change,
                 old_quantity, new_quantity, reference, created_at)
                VALUES (?, ?, 'RESTOCK', ?, ?, ?, 'Manual restock', ?)
            """, (item_id, row["name"], add_qty, old_qty, new_qty, now))

            # Update daily record
            purchase_cost = float(row["purchase_price"] or 0) * add_qty
            _update_daily_record_add(cursor, add_qty, purchase_cost)

            conn.commit()
        conn.close()
        return True
    except Exception as e:
        return str(e)


def set_stock(item_id, new_qty):
    try:
        conn = get_connection()
        cursor = conn.cursor()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute(
            "SELECT * FROM inventory WHERE id=?", (item_id,)
        )
        row = cursor.fetchone()
        if row:
            old_qty = row["stock_quantity"]
            diff = int(new_qty) - old_qty
            cursor.execute(
                "UPDATE inventory SET stock_quantity=?, last_updated=? WHERE id=?",
                (int(new_qty), now, item_id)
            )
            cursor.execute("""
                INSERT INTO stock_history
                (item_id, item_name, action_type, quantity_change,
                 old_quantity, new_quantity, reference, created_at)
                VALUES (?, ?, 'ADJUST', ?, ?, ?, 'Stock adjustment', ?)
            """, (item_id, row["name"], diff, old_qty, int(new_qty), now))
            conn.commit()
        conn.close()
        return True
    except Exception as e:
        return str(e)


def delete_item(item_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM inventory WHERE id=?", (item_id,))
    conn.commit()
    conn.close()
    return True


def get_item_by_id(item_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM inventory WHERE id=?", (item_id,))
    row = cursor.fetchone()
    conn.close()
    return dict(row) if row else None


def get_low_stock_items(threshold=None):
    if threshold is None:
        threshold = config.LOW_STOCK_THRESHOLD
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT * FROM inventory
        WHERE stock_quantity <= ? AND stock_quantity > 0
        ORDER BY stock_quantity ASC
    """, (threshold,))
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_out_of_stock_items():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM inventory WHERE stock_quantity = 0 ORDER BY name"
    )
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_all_categories():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT DISTINCT category FROM inventory WHERE category != '' ORDER BY category"
    )
    rows = cursor.fetchall()
    conn.close()
    return [row["category"] for row in rows]


def get_all_vendors_list():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT DISTINCT vendor FROM inventory WHERE vendor != '' ORDER BY vendor"
    )
    rows = cursor.fetchall()
    conn.close()
    return [row["vendor"] for row in rows]


def total_inventory_worth():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            COALESCE(SUM(stock_quantity), 0) as total_qty,
            COALESCE(SUM(purchase_price * stock_quantity), 0) as total_purchase,
            COALESCE(SUM(selling_price * stock_quantity), 0) as total_sale
        FROM inventory
    """)
    row = cursor.fetchone()
    conn.close()
    tp = row["total_purchase"] or 0
    ts = row["total_sale"] or 0
    return {
        "total_qty": row["total_qty"] or 0,
        "total_purchase": round(tp, 2),
        "total_sale": round(ts, 2),
        "expected_profit": round(ts - tp, 2)
    }


def category_summary():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            category,
            COUNT(*) as item_count,
            COALESCE(SUM(stock_quantity), 0) as total_qty,
            COALESCE(SUM(purchase_price * stock_quantity), 0) as total_purchase,
            COALESCE(SUM(selling_price * stock_quantity), 0) as total_sale
        FROM inventory GROUP BY category ORDER BY total_sale DESC
    """)
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def vendor_summary():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT
            vendor,
            COUNT(*) as item_count,
            COALESCE(SUM(stock_quantity), 0) as total_qty,
            COALESCE(SUM(purchase_price * stock_quantity), 0) as total_purchase
        FROM inventory WHERE vendor != ''
        GROUP BY vendor ORDER BY total_purchase DESC
    """)
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_inventory_stats():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT COUNT(*) as total FROM inventory")
    total_items = cursor.fetchone()["total"]

    cursor.execute(
        "SELECT COUNT(*) as total FROM inventory WHERE stock_quantity = 0"
    )
    out_of_stock = cursor.fetchone()["total"]

    cursor.execute(
        "SELECT COUNT(*) as total FROM inventory WHERE stock_quantity <= ? AND stock_quantity > 0",
        (config.LOW_STOCK_THRESHOLD,)
    )
    low_stock = cursor.fetchone()["total"]

    cursor.execute("SELECT COUNT(DISTINCT category) as total FROM inventory")
    total_categories = cursor.fetchone()["total"]

    cursor.execute(
        "SELECT COUNT(DISTINCT vendor) as total FROM inventory WHERE vendor != ''"
    )
    total_vendors = cursor.fetchone()["total"]

    conn.close()
    return {
        "total_items": total_items,
        "out_of_stock": out_of_stock,
        "low_stock": low_stock,
        "total_categories": total_categories,
        "total_vendors": total_vendors
    }


def get_stock_history(item_id=None, limit=100):
    conn = get_connection()
    cursor = conn.cursor()
    if item_id:
        cursor.execute(
            "SELECT * FROM stock_history WHERE item_id=? ORDER BY id DESC LIMIT ?",
            (item_id, limit)
        )
    else:
        cursor.execute(
            "SELECT * FROM stock_history ORDER BY id DESC LIMIT ?",
            (limit,)
        )
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_item_full_details(item_id):
    """Get complete item details with all history"""
    item = get_item_by_id(item_id)
    if not item:
        return None

    conn = get_connection()
    cursor = conn.cursor()

    # Stock history
    cursor.execute(
        "SELECT * FROM stock_history WHERE item_id=? ORDER BY id DESC LIMIT 50",
        (item_id,)
    )
    stock_hist = [dict(r) for r in cursor.fetchall()]

    # Sales for this item
    cursor.execute("""
        SELECT * FROM sales WHERE item_id=? ORDER BY created_at DESC LIMIT 50
    """, (item_id,))
    sales_hist = [dict(r) for r in cursor.fetchall()]

    # Sales summary
    cursor.execute("""
        SELECT
            COALESCE(SUM(quantity), 0) as total_sold,
            COALESCE(SUM(sale_price * quantity), 0) as total_revenue,
            COALESCE(SUM(profit), 0) as total_profit,
            COUNT(*) as total_transactions
        FROM sales WHERE item_id=?
    """, (item_id,))
    summary = dict(cursor.fetchone())

    # Payment method breakdown
    cursor.execute("""
        SELECT payment_method,
            COUNT(*) as count,
            COALESCE(SUM(sale_price * quantity), 0) as total
        FROM sales WHERE item_id=?
        GROUP BY payment_method
    """, (item_id,))
    payment_breakdown = [dict(r) for r in cursor.fetchall()]

    # Daily sales for this item
    cursor.execute("""
        SELECT DATE(created_at) as sale_date,
            SUM(quantity) as qty,
            SUM(sale_price * quantity) as revenue,
            SUM(profit) as profit
        FROM sales WHERE item_id=?
        GROUP BY DATE(created_at)
        ORDER BY sale_date DESC LIMIT 30
    """, (item_id,))
    daily_sales = [dict(r) for r in cursor.fetchall()]

    # Loans for this item
    cursor.execute("""
        SELECT * FROM loans WHERE item_id=? ORDER BY created_at DESC LIMIT 20
    """, (item_id,))
    loan_hist = [dict(r) for r in cursor.fetchall()]

    conn.close()

    return {
        "item": item,
        "stock_history": stock_hist,
        "sales_history": sales_hist,
        "sales_summary": summary,
        "payment_breakdown": payment_breakdown,
        "daily_sales": daily_sales,
        "loan_history": loan_hist
    }


def _update_daily_record_add(cursor, qty_added, purchase_amount):
    """Update daily record when items are added"""
    today = datetime.now().strftime("%Y-%m-%d")
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute("SELECT id FROM daily_records WHERE record_date=?", (today,))
    row = cursor.fetchone()

    if row:
        cursor.execute("""
            UPDATE daily_records SET
                items_added = items_added + ?,
                total_purchase_amount = total_purchase_amount + ?,
                stock_added = stock_added + ?,
                updated_at = ?
            WHERE record_date = ?
        """, (qty_added, purchase_amount, qty_added, now, today))
    else:
        cursor.execute("""
            INSERT INTO daily_records
            (record_date, items_added, stock_added, total_purchase_amount,
             created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (today, qty_added, qty_added, purchase_amount, now, now))