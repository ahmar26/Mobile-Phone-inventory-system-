# ==========================================
# KHAN ERP PRO - IMPORT/EXPORT v5.0
# All file formats supported
# Created by MR AHMED
# ==========================================

import inventory
import os


def import_inventory_csv(path):
    """Import inventory from CSV, XLS, XLSX, or any spreadsheet format"""

    try:
        import pandas as pd
    except ImportError:
        return "pandas not installed. Run: pip install pandas openpyxl xlrd"

    if not os.path.exists(path):
        return "File not found: " + str(path)

    extension = path.split(".")[-1].lower()

    df = None

    try:
        if extension == "csv":
            for encoding in ['utf-8', 'utf-8-sig', 'latin-1', 'cp1252', 'iso-8859-1']:
                try:
                    df = pd.read_csv(path, encoding=encoding)
                    break
                except Exception:
                    continue
            if df is None:
                df = pd.read_csv(path, encoding='utf-8', errors='ignore')

        elif extension == "xlsx":
            try:
                df = pd.read_excel(path, engine='openpyxl')
            except Exception:
                try:
                    df = pd.read_excel(path)
                except Exception as e2:
                    return "XLSX Read Error: " + str(e2)

        elif extension == "xls":
            try:
                df = pd.read_excel(path, engine='xlrd')
            except Exception:
                try:
                    df = pd.read_excel(path)
                except Exception as e3:
                    return "XLS Read Error: " + str(e3)

        elif extension == "json":
            try:
                df = pd.read_json(path)
            except Exception as e5:
                return "JSON Read Error: " + str(e5)

        else:
            for engine in ['openpyxl', 'xlrd', None]:
                try:
                    if engine:
                        df = pd.read_excel(path, engine=engine)
                    else:
                        df = pd.read_excel(path)
                    break
                except Exception:
                    continue
            if df is None:
                try:
                    df = pd.read_csv(path)
                except Exception:
                    return "Unsupported file format: ." + extension

    except Exception as e:
        return "File Read Error: " + str(e)

    if df is None:
        return "Could not read file."

    if df.empty:
        return "File is empty"

    df.columns = df.columns.str.strip().str.lower()
    df = df.dropna(how='all')

    if df.empty:
        return "File has no data rows"

    all_cols = [c.strip().lower() for c in df.columns]

    is_khan_format = (
        "part name" in all_cols and
        "part number" in all_cols and
        "mobile model" in all_cols
    )

    column_map = {
        "name": ["part number", "name", "item", "product", "item name",
                  "product name", "description", "article"],
        "category": ["part name", "category", "type", "group", "mobile model"],
        "vendor": ["brand", "vendor", "supplier", "company", "manufacturer"],
        "qty": ["quantity in stock", "qty", "quantity", "stock",
                "stock quantity", "in stock", "available"],
        "purchase": ["purchase price", "cost", "buy", "buying price",
                     "cost price", "unit cost", "purchase"],
        "selling": ["sale price", "selling price", "price", "sell price",
                    "mrp", "retail price", "selling"],
    }

    def find_column(possible_names):
        for col in df.columns:
            if col.strip().lower() in possible_names:
                return col
        return None

    if is_khan_format:
        name_col = find_column(["part number"])
        category_col = find_column(["part name"])
        vendor_col = find_column(["brand"])
        qty_col = find_column(["quantity in stock"])
        purchase_col = find_column(["purchase price"])
        selling_col = find_column(["sale price"])
    else:
        name_col = find_column(column_map["name"])
        category_col = find_column(column_map["category"])
        vendor_col = find_column(column_map["vendor"])
        qty_col = find_column(column_map["qty"])
        purchase_col = find_column(column_map["purchase"])
        selling_col = find_column(column_map["selling"])

    if not name_col:
        available = ", ".join(df.columns.tolist())
        return "Required 'Name' column not found. Available: " + available

    added = 0
    updated = 0
    skipped = 0
    errors = 0

    try:
        all_items = inventory.get_all_items()
        item_lookup = {}
        for item in all_items:
            key = item["name"].strip().lower()
            item_lookup[key] = item
    except Exception:
        item_lookup = {}

    for idx, row in df.iterrows():
        try:
            raw_name = str(row.get(name_col, "")).strip()
            if not raw_name or raw_name.lower() == "nan":
                skipped += 1
                continue
            name = " ".join(raw_name.split())

            category = "General"
            if category_col:
                raw_cat = str(row.get(category_col, "")).strip()
                if raw_cat and raw_cat.lower() != "nan":
                    category = " ".join(raw_cat.split())

            vendor = ""
            if vendor_col:
                raw_vendor = str(row.get(vendor_col, "")).strip()
                if raw_vendor and raw_vendor.lower() != "nan":
                    vendor = raw_vendor

            qty = 0
            if qty_col:
                try:
                    qty = int(float(str(row.get(qty_col, 0)).strip().replace(",", "")))
                except Exception:
                    qty = 0

            purchase = 0.0
            if purchase_col:
                try:
                    purchase = float(str(row.get(purchase_col, 0)).strip().replace(",", ""))
                except Exception:
                    purchase = 0.0

            selling = 0.0
            if selling_col:
                try:
                    selling = float(str(row.get(selling_col, 0)).strip().replace(",", ""))
                except Exception:
                    selling = 0.0

            lookup_key = name.strip().lower()

            if lookup_key in item_lookup:
                existing = item_lookup[lookup_key]
                inventory.update_quantity(existing["id"], qty)
                if purchase > 0 or selling > 0:
                    try:
                        inventory.update_item(
                            existing["id"], existing["name"],
                            existing.get("category", category),
                            existing.get("vendor", vendor),
                            purchase if purchase > 0 else existing.get("purchase_price", 0),
                            selling if selling > 0 else existing.get("selling_price", 0)
                        )
                    except Exception:
                        pass
                updated += 1
            else:
                result = inventory.add_item(name, category, vendor, qty, purchase, selling)
                if result is True:
                    item_lookup[lookup_key] = {"id": -1, "name": name}
                    added += 1
                else:
                    errors += 1

        except Exception:
            errors += 1
            continue

    total_processed = added + updated + skipped + errors
    result = "Import Complete!"
    result += " | " + str(added) + " Added"
    result += " | " + str(updated) + " Updated"
    if skipped > 0:
        result += " | " + str(skipped) + " Skipped"
    if errors > 0:
        result += " | " + str(errors) + " Errors"
    result += " | Total: " + str(total_processed)
    return result


def export_inventory_csv(filepath="export_inventory.csv"):
    try:
        import pandas as pd
        items = inventory.get_all_items()
        if not items:
            return "No items to export"
        export_data = []
        for item in items:
            export_data.append({
                "ID": item.get("id", ""),
                "Name": item.get("name", ""),
                "Category": item.get("category", ""),
                "Vendor": item.get("vendor", ""),
                "Stock": item.get("stock_quantity", 0),
                "Purchase Price": item.get("purchase_price", 0),
                "Selling Price": item.get("selling_price", 0),
                "Profit/Unit": round(
                    float(item.get("selling_price", 0)) - float(item.get("purchase_price", 0)), 2
                ),
                "Total Value": round(
                    float(item.get("selling_price", 0)) * int(item.get("stock_quantity", 0)), 2
                ),
                "Date Added": item.get("date_added", ""),
                "Last Updated": item.get("last_updated", ""),
            })
        df = pd.DataFrame(export_data)
        df.to_csv(filepath, index=False)
        return "Exported " + str(len(items)) + " items to " + filepath
    except Exception as e:
        return "Export Error: " + str(e)


def export_sales_csv(filepath="export_sales.csv"):
    try:
        import pandas as pd
        import sales
        all_sales = sales.get_all_sales()
        if not all_sales:
            return "No sales to export"
        df = pd.DataFrame(all_sales)
        df.to_csv(filepath, index=False)
        return "Exported " + str(len(all_sales)) + " sales to " + filepath
    except Exception as e:
        return "Export Error: " + str(e)


def export_loans_csv(filepath="export_loans.csv"):
    try:
        import pandas as pd
        import loans
        all_loans = loans.get_all_loans()
        if not all_loans:
            return "No loans to export"
        df = pd.DataFrame(all_loans)
        df.to_csv(filepath, index=False)
        return "Exported " + str(len(all_loans)) + " loans to " + filepath
    except Exception as e:
        return "Export Error: " + str(e)