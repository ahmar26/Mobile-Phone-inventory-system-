# ==========================================
# KHAN ERP PRO v5.0 - FULL WEB UI
# ALL Features + Loans + Daily Records
# Payment Methods: Cash/Credit/Loan/Online
# Created by MR AHMED
# ==========================================

from bottle import Bottle, run, request, redirect, response
import config
import db_manager
import inventory
import sales
import vendors
import customers
import expenses
import loans
import import_export
import backup_manager
import logger
import json
from datetime import datetime

app = Bottle()


# =====================================================
# THEME CSS
# =====================================================

def get_theme_css():
    return """
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
        * { margin: 0; padding: 0; box-sizing: border-box; }
        :root {
            --bg-primary: #0a0e1a;
            --bg-secondary: #111827;
            --bg-card: #1a1f35;
            --bg-card-hover: #1f2747;
            --border-color: #2a3152;
            --text-primary: #f1f5f9;
            --text-secondary: #94a3b8;
            --accent-blue: #3b82f6;
            --accent-purple: #8b5cf6;
            --accent-green: #10b981;
            --accent-red: #ef4444;
            --accent-yellow: #f59e0b;
            --accent-cyan: #06b6d4;
            --gradient-1: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            --gradient-2: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
            --gradient-3: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);
            --gradient-4: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
            --gradient-5: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
            --shadow-card: 0 4px 20px rgba(0,0,0,0.2);
            --shadow-glow: 0 0 40px rgba(59,130,246,0.15);
        }
        body { font-family:'Inter',sans-serif; background:var(--bg-primary); color:var(--text-primary); display:flex; min-height:100vh; overflow-x:hidden; }
        ::-webkit-scrollbar { width:6px; }
        ::-webkit-scrollbar-track { background:var(--bg-secondary); }
        ::-webkit-scrollbar-thumb { background:var(--accent-blue); border-radius:3px; }
        .sidebar { width:260px; background:var(--bg-secondary); border-right:1px solid var(--border-color); height:100vh; position:fixed; overflow-y:auto; z-index:100; }
        .sidebar-header { padding:24px 20px; background:var(--gradient-1); text-align:center; }
        .sidebar-header h2 { font-size:20px; font-weight:800; letter-spacing:1px; }
        .sidebar-header p { font-size:11px; opacity:0.8; margin-top:4px; }
        .nav-section { padding:12px 12px 4px; font-size:10px; text-transform:uppercase; letter-spacing:2px; color:var(--text-secondary); font-weight:600; }
        .sidebar a { display:flex; align-items:center; gap:12px; color:var(--text-secondary); text-decoration:none; padding:11px 18px; margin:2px 10px; border-radius:10px; font-size:13.5px; font-weight:500; transition:all 0.25s ease; }
        .sidebar a:hover { background:rgba(59,130,246,0.1); color:var(--text-primary); transform:translateX(4px); }
        .sidebar a.active { background:var(--gradient-1); color:white; box-shadow:0 4px 15px rgba(102,126,234,0.4); }
        .sidebar a .icon { font-size:18px; min-width:24px; text-align:center; }
        .main { flex:1; margin-left:260px; padding:30px; min-height:100vh; }
        .page-header { display:flex; justify-content:space-between; align-items:center; margin-bottom:28px; padding-bottom:20px; border-bottom:1px solid var(--border-color); flex-wrap:wrap; gap:10px; }
        .page-header h1 { font-size:28px; font-weight:700; background:var(--gradient-1); -webkit-background-clip:text; -webkit-text-fill-color:transparent; }
        .page-header .breadcrumb { font-size:13px; color:var(--text-secondary); }
        .card { background:var(--bg-card); border:1px solid var(--border-color); border-radius:16px; padding:24px; margin-bottom:24px; box-shadow:var(--shadow-card); transition:all 0.3s ease; animation:fadeInUp 0.5s ease; }
        .card:hover { border-color:rgba(59,130,246,0.3); }
        .card h2 { font-size:18px; font-weight:700; margin-bottom:16px; display:flex; align-items:center; gap:10px; }
        .card h3 { font-size:15px; font-weight:600; margin-bottom:12px; color:var(--text-secondary); }
        .stats-grid { display:grid; grid-template-columns:repeat(auto-fit,minmax(200px,1fr)); gap:18px; margin-bottom:28px; }
        .stat-card { background:var(--bg-card); border:1px solid var(--border-color); border-radius:16px; padding:22px; transition:all 0.3s ease; position:relative; overflow:hidden; animation:fadeInUp 0.5s ease; }
        .stat-card::before { content:''; position:absolute; top:0; left:0; right:0; height:3px; border-radius:16px 16px 0 0; }
        .stat-card.blue::before { background:var(--gradient-3); }
        .stat-card.green::before { background:var(--gradient-4); }
        .stat-card.purple::before { background:var(--gradient-1); }
        .stat-card.red::before { background:var(--gradient-2); }
        .stat-card.yellow::before { background:var(--gradient-5); }
        .stat-card.cyan::before { background:linear-gradient(135deg,#06b6d4,#3b82f6); }
        .stat-card:hover { transform:translateY(-4px); box-shadow:var(--shadow-glow); }
        .stat-card .stat-icon { font-size:32px; margin-bottom:10px; }
        .stat-card .stat-value { font-size:24px; font-weight:800; margin-bottom:4px; }
        .stat-card .stat-label { font-size:11px; color:var(--text-secondary); text-transform:uppercase; letter-spacing:1px; font-weight:600; }
        table { width:100%; border-collapse:separate; border-spacing:0; }
        thead th { background:rgba(59,130,246,0.08); padding:14px 16px; text-align:left; font-size:11px; text-transform:uppercase; letter-spacing:1.5px; font-weight:700; color:var(--accent-blue); border-bottom:2px solid var(--border-color); }
        thead th:first-child { border-radius:10px 0 0 0; }
        thead th:last-child { border-radius:0 10px 0 0; }
        tbody td { padding:12px 16px; border-bottom:1px solid rgba(42,49,82,0.5); font-size:13px; }
        tbody tr { transition:all 0.2s ease; }
        tbody tr:hover { background:rgba(59,130,246,0.05); }
        .btn { padding:9px 20px; border:none; border-radius:10px; cursor:pointer; font-size:13px; font-weight:600; font-family:'Inter',sans-serif; transition:all 0.25s ease; display:inline-flex; align-items:center; gap:8px; text-decoration:none; color:white; }
        .btn-primary { background:var(--gradient-1); box-shadow:0 4px 15px rgba(102,126,234,0.3); }
        .btn-primary:hover { transform:translateY(-2px); box-shadow:0 6px 25px rgba(102,126,234,0.5); }
        .btn-success { background:var(--gradient-4); color:#064e3b; }
        .btn-danger { background:var(--gradient-2); }
        .btn-warning { background:var(--gradient-5); color:#78350f; }
        .btn-info { background:var(--gradient-3); color:#0c4a6e; }
        .btn-sm { padding:5px 12px; font-size:11px; border-radius:7px; }
        .form-group { margin-bottom:16px; }
        .form-group label { display:block; font-size:12px; font-weight:600; color:var(--text-secondary); margin-bottom:6px; text-transform:uppercase; letter-spacing:1px; }
        input,select,textarea { padding:11px 16px; background:var(--bg-primary); border:1px solid var(--border-color); border-radius:10px; color:var(--text-primary); font-size:14px; font-family:'Inter',sans-serif; transition:all 0.25s ease; width:100%; }
        input:focus,select:focus,textarea:focus { outline:none; border-color:var(--accent-blue); box-shadow:0 0 0 3px rgba(59,130,246,0.15); }
        .form-row { display:grid; grid-template-columns:repeat(auto-fit,minmax(180px,1fr)); gap:16px; }
        .search-container { position:relative; margin-bottom:20px; }
        .search-container input { padding-left:44px; font-size:15px; height:48px; }
        .search-container .search-icon { position:absolute; left:16px; top:50%; transform:translateY(-50%); font-size:18px; color:var(--text-secondary); }
        .badge { display:inline-flex; align-items:center; padding:3px 10px; border-radius:20px; font-size:11px; font-weight:700; }
        .badge-success { background:rgba(16,185,129,0.15); color:var(--accent-green); }
        .badge-danger { background:rgba(239,68,68,0.15); color:var(--accent-red); }
        .badge-warning { background:rgba(245,158,11,0.15); color:var(--accent-yellow); }
        .badge-info { background:rgba(59,130,246,0.15); color:var(--accent-blue); }
        .badge-purple { background:rgba(139,92,246,0.15); color:var(--accent-purple); }
        .badge-cyan { background:rgba(6,182,212,0.15); color:var(--accent-cyan); }
        .alert { padding:14px 20px; border-radius:12px; margin-bottom:20px; font-size:14px; font-weight:500; display:flex; align-items:center; gap:10px; animation:fadeInDown 0.4s ease; }
        .alert-success { background:rgba(16,185,129,0.12); border:1px solid rgba(16,185,129,0.3); color:var(--accent-green); }
        .alert-danger { background:rgba(239,68,68,0.12); border:1px solid rgba(239,68,68,0.3); color:var(--accent-red); }
        .alert-warning { background:rgba(245,158,11,0.12); border:1px solid rgba(245,158,11,0.3); color:var(--accent-yellow); }
        .alert-info { background:rgba(59,130,246,0.12); border:1px solid rgba(59,130,246,0.3); color:var(--accent-blue); }
        .tabs { display:flex; gap:4px; margin-bottom:24px; background:var(--bg-secondary); padding:4px; border-radius:12px; border:1px solid var(--border-color); flex-wrap:wrap; }
        .tabs a { padding:10px 20px; border-radius:8px; text-decoration:none; color:var(--text-secondary); font-size:13px; font-weight:600; transition:all 0.2s ease; }
        .tabs a:hover { background:rgba(59,130,246,0.1); color:var(--text-primary); }
        .tabs a.active { background:var(--gradient-1); color:white; }
        .grid-2 { display:grid; grid-template-columns:1fr 1fr; gap:24px; }
        .grid-3 { display:grid; grid-template-columns:1fr 1fr 1fr; gap:24px; }
        .action-link { color:var(--accent-blue); text-decoration:none; font-weight:600; font-size:12px; padding:4px 10px; border-radius:6px; transition:all 0.2s ease; }
        .action-link:hover { background:rgba(59,130,246,0.1); }
        .action-link.danger { color:var(--accent-red); }
        .action-link.danger:hover { background:rgba(239,68,68,0.1); }
        .action-link.success { color:var(--accent-green); }
        .action-link.success:hover { background:rgba(16,185,129,0.1); }
        .empty-state { text-align:center; padding:60px 20px; color:var(--text-secondary); }
        .empty-state .icon { font-size:48px; margin-bottom:16px; }
        .empty-state h3 { font-size:18px; margin-bottom:8px; color:var(--text-primary); }
        .profit-positive { color:var(--accent-green); font-weight:700; }
        .profit-negative { color:var(--accent-red); font-weight:700; }
        .number-highlight { font-variant-numeric:tabular-nums; font-weight:600; }
        .footer { text-align:center; padding:30px; margin-top:40px; border-top:1px solid var(--border-color); color:var(--text-secondary); font-size:13px; }
        .footer strong { color:var(--accent-blue); }
        @keyframes fadeInUp { from { opacity:0; transform:translateY(20px); } to { opacity:1; transform:translateY(0); } }
        @keyframes fadeInDown { from { opacity:0; transform:translateY(-20px); } to { opacity:1; transform:translateY(0); } }
        @keyframes fadeIn { from { opacity:0; } to { opacity:1; } }
        .animate-fade { animation:fadeIn 0.5s ease; }
        .delay-1 { animation-delay:0.1s; animation-fill-mode:both; }
        .delay-2 { animation-delay:0.2s; animation-fill-mode:both; }
        .delay-3 { animation-delay:0.3s; animation-fill-mode:both; }
        .delay-4 { animation-delay:0.4s; animation-fill-mode:both; }
        .delay-5 { animation-delay:0.5s; animation-fill-mode:both; }
        .delay-6 { animation-delay:0.6s; animation-fill-mode:both; }
        @media (max-width:768px) {
            .sidebar { width:60px; }
            .sidebar a span { display:none; }
            .sidebar .nav-section { display:none; }
            .sidebar-header h2 { font-size:12px; }
            .sidebar-header p { display:none; }
            .main { margin-left:60px; padding:16px; }
            .stats-grid { grid-template-columns:1fr 1fr; }
            .grid-2,.grid-3 { grid-template-columns:1fr; }
            .form-row { grid-template-columns:1fr; }
        }
    </style>
    """


def get_theme_js():
    return """
    <script>
        function liveSearch(inputId, tableId) {
            var input = document.getElementById(inputId);
            if (!input) return;
            input.addEventListener('keyup', function() {
                var filter = this.value.toLowerCase();
                var table = document.getElementById(tableId);
                if (!table) return;
                var rows = table.getElementsByTagName('tr');
                for (var i = 1; i < rows.length; i++) {
                    var cells = rows[i].getElementsByTagName('td');
                    var found = false;
                    for (var j = 0; j < cells.length; j++) {
                        if (cells[j].textContent.toLowerCase().indexOf(filter) > -1) { found = true; break; }
                    }
                    rows[i].style.display = found ? '' : 'none';
                }
            });
        }
        function confirmDelete(url, name) {
            if (confirm('Delete "' + name + '"?')) { window.location.href = url; }
        }
        function updateSaleFields() {
            var sel = document.getElementById('item_select');
            if (!sel) return;
            var opt = sel.options[sel.selectedIndex];
            if (opt && opt.value) {
                var priceInput = document.getElementById('sale_price_input');
                var purchaseHidden = document.getElementById('purchase_price_hidden');
                var stockInfo = document.getElementById('stock_info');
                var qtyInput = document.getElementById('sale_qty_input');
                if (priceInput) priceInput.value = opt.getAttribute('data-price') || '';
                if (purchaseHidden) purchaseHidden.value = opt.getAttribute('data-purchase') || '';
                if (stockInfo) stockInfo.innerHTML = 'Available Stock: <strong>' + (opt.getAttribute('data-stock') || '0') + '</strong>';
                if (qtyInput) qtyInput.max = opt.getAttribute('data-stock') || '';
                calcTotal(); calcProfit();
            }
        }
        function calcProfit() {
            var purchase = parseFloat(document.getElementById('purchase_price_hidden') ? document.getElementById('purchase_price_hidden').value : 0);
            var selling = parseFloat(document.getElementById('sale_price_input') ? document.getElementById('sale_price_input').value : 0);
            var qty = parseInt(document.getElementById('sale_qty_input') ? document.getElementById('sale_qty_input').value : 1);
            var el = document.getElementById('profit_preview');
            if (el) {
                var profit = (selling - purchase) * qty;
                el.textContent = 'Estimated Profit: Rs. ' + profit.toFixed(2);
                el.style.color = profit >= 0 ? '#10b981' : '#ef4444';
            }
        }
        function calcTotal() {
            var price = parseFloat(document.getElementById('sale_price_input') ? document.getElementById('sale_price_input').value : 0);
            var qty = parseInt(document.getElementById('sale_qty_input') ? document.getElementById('sale_qty_input').value : 1);
            var el = document.getElementById('sale_total_preview');
            if (el) { el.textContent = 'Total: Rs. ' + (price * qty).toFixed(2); }
        }
        document.addEventListener('DOMContentLoaded', function() {
            liveSearch('inventorySearch', 'inventoryTable');
            liveSearch('salesSearch', 'salesTable');
            liveSearch('vendorSearch', 'vendorTable');
            liveSearch('customerSearch', 'customerTable');
            liveSearch('expenseSearch', 'expenseTable');
            liveSearch('logSearch', 'logTable');
            liveSearch('loanSearch', 'loanTable');
            liveSearch('stockHistSearch', 'stockHistTable');
            var itemSelect = document.getElementById('item_select');
            if (itemSelect && itemSelect.value) { updateSaleFields(); }
        });
    </script>
    """


# =====================================================
# TEMPLATE RENDERER
# =====================================================

def render_page(title, body, active=""):
    nav_items = [
        ("dashboard", "/", "📊", "Dashboard"),
        ("", "", "", "---MAIN"),
        ("inventory", "/inventory", "📦", "Inventory"),
        ("sell", "/sell", "🛒", "Sell Item"),
        ("sales", "/sales", "💰", "Sales History"),
        ("loans", "/loans", "🏦", "Loans/Credit"),
        ("", "", "", "---REPORTS"),
        ("daily-records", "/daily-records", "📅", "Daily Records"),
        ("low-stock", "/low-stock", "⚠️", "Low Stock"),
        ("out-of-stock", "/out-of-stock", "🚫", "Out of Stock"),
        ("profit", "/profit", "📈", "Profit Analysis"),
        ("top-items", "/top-items", "🏆", "Top Items"),
        ("top-customers", "/top-customers", "👑", "Top Customers"),
        ("stock-history", "/stock-history", "📋", "Stock History"),
        ("", "", "", "---MANAGE"),
        ("vendors", "/vendors", "🏭", "Vendors"),
        ("customers", "/customers", "👥", "Customers"),
        ("expenses", "/expenses", "💸", "Expenses"),
        ("", "", "", "---SYSTEM"),
        ("import", "/import", "📥", "Import Data"),
        ("export", "/export", "📤", "Export Data"),
        ("backup", "/backup", "💾", "Backup"),
        ("logs", "/logs", "📋", "Activity Logs"),
    ]

    nav_html = ""
    for item in nav_items:
        if item[2] == "" and item[3].startswith("---"):
            section = item[3].replace("---", "")
            nav_html += '<div class="nav-section">' + section + '</div>'
        else:
            active_class = "active" if item[0] == active else ""
            nav_html += '<a href="' + item[1] + '" class="' + active_class + '"><span class="icon">' + item[2] + '</span><span>' + item[3] + '</span></a>'

    footer = """
    <div class="footer">
        💎 <strong>KHAN ERP PRO</strong> v""" + str(config.VERSION) + """ |
        Created by <strong>""" + config.CREATED_BY + """</strong> |
        """ + datetime.now().strftime("%Y-%m-%d %H:%M") + """
    </div>
    """

    return """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width,initial-scale=1.0">
    <title>""" + title + """ | KHAN ERP PRO</title>
    """ + get_theme_css() + """
</head>
<body>
    <div class="sidebar">
        <div class="sidebar-header">
            <h2>💎 KHAN ERP</h2>
            <p>v""" + str(config.VERSION) + """ by """ + config.CREATED_BY + """</p>
        </div>
        """ + nav_html + """
    </div>
    <div class="main">
        """ + body + footer + """
    </div>
    """ + get_theme_js() + """
</body>
</html>"""


# =====================================================
# FORMAT HELPERS
# =====================================================

def fmt_money(val):
    try:
        return config.CURRENCY + " {:,.2f}".format(float(val))
    except Exception:
        return config.CURRENCY + " 0.00"

def fmt_number(val):
    try:
        return "{:,}".format(int(val))
    except Exception:
        return "0"

def stock_badge(qty):
    try:
        qty = int(qty)
    except Exception:
        qty = 0
    if qty == 0:
        return '<span class="badge badge-danger">OUT OF STOCK</span>'
    elif qty <= config.LOW_STOCK_THRESHOLD:
        return '<span class="badge badge-warning">LOW: ' + str(qty) + '</span>'
    else:
        return '<span class="badge badge-success">' + str(qty) + '</span>'

def profit_color(val):
    try:
        v = float(val)
        if v > 0:
            return '<span class="profit-positive">+' + fmt_money(v) + '</span>'
        elif v < 0:
            return '<span class="profit-negative">' + fmt_money(v) + '</span>'
        else:
            return fmt_money(0)
    except Exception:
        return fmt_money(0)

def payment_badge(method):
    m = str(method).upper()
    if m == "CASH":
        return '<span class="badge badge-success">💵 CASH</span>'
    elif m == "CREDIT":
        return '<span class="badge badge-warning">💳 CREDIT</span>'
    elif m == "LOAN":
        return '<span class="badge badge-danger">🏦 LOAN</span>'
    elif m == "ONLINE":
        return '<span class="badge badge-info">📱 ONLINE</span>'
    elif m == "CHEQUE":
        return '<span class="badge badge-purple">📄 CHEQUE</span>'
    else:
        return '<span class="badge badge-info">' + m + '</span>'

def loan_status_badge(status):
    s = str(status).upper()
    if s == "PAID":
        return '<span class="badge badge-success">✅ PAID</span>'
    elif s == "PARTIAL":
        return '<span class="badge badge-warning">⚡ PARTIAL</span>'
    elif s == "PENDING":
        return '<span class="badge badge-danger">⏳ PENDING</span>'
    elif s == "OVERDUE":
        return '<span class="badge badge-danger">🚨 OVERDUE</span>'
    else:
        return '<span class="badge badge-info">' + s + '</span>'

def safe_str(val):
    if val is None:
        return ""
    return str(val).replace("'", "\\'").replace('"', "&quot;")


# =====================================================
# DASHBOARD
# =====================================================

@app.route("/")
def dashboard():
    try: inv = inventory.total_inventory_worth()
    except: inv = {"total_qty":0,"total_purchase":0,"total_sale":0,"expected_profit":0}
    try: stats = inventory.get_inventory_stats()
    except: stats = {"total_items":0,"out_of_stock":0,"low_stock":0,"total_categories":0,"total_vendors":0}
    try: sales_sum = sales.get_sales_summary()
    except: sales_sum = {"total_qty":0,"total_sales":0,"total_profit":0}
    try: today_sum = sales.get_today_summary()
    except: today_sum = {"total_qty":0,"total_sales":0,"total_profit":0}
    try: profit_data = sales.get_profit_analysis()
    except: profit_data = {"total_gain":0,"total_loss":0,"net_profit":0,"avg_profit_per_sale":0,"total_transactions":0}
    try: low_items = inventory.get_low_stock_items()
    except: low_items = []
    try: top_items = sales.get_top_selling_items(5)
    except: top_items = []
    try: categories = inventory.category_summary()
    except: categories = []
    try: total_exp = expenses.total_expenses()
    except: total_exp = 0
    try: today_exp = expenses.today_total_expenses()
    except: today_exp = 0
    try: loan_sum = loans.get_loan_summary()
    except: loan_sum = {"total_loans":0,"total_remaining":0,"overdue_count":0,"total_loan_amount":0,"total_recovered":0}
    try: pay_summary = sales.get_today_payment_summary()
    except: pay_summary = []

    net_after_expenses = float(profit_data.get("net_profit",0)) - float(total_exp)

    # Today payment breakdown
    today_cash = 0
    today_credit = 0
    today_loan_amt = 0
    for ps in pay_summary:
        m = str(ps.get("payment_method","")).upper()
        if m == "CASH": today_cash = ps.get("total_amount", 0)
        elif m == "CREDIT": today_credit = ps.get("total_amount", 0)
        elif m == "LOAN": today_loan_amt = ps.get("total_amount", 0)

    # Category table
    cat_html = ""
    for c in categories:
        p = (c.get("total_sale",0) or 0) - (c.get("total_purchase",0) or 0)
        cat_html += "<tr>"
        cat_html += '<td><span class="badge badge-info">' + str(c.get("category","N/A")) + "</span></td>"
        cat_html += '<td class="number-highlight">' + str(c.get("item_count",0)) + "</td>"
        cat_html += '<td class="number-highlight">' + fmt_number(c.get("total_qty",0)) + "</td>"
        cat_html += '<td class="number-highlight">' + fmt_money(c.get("total_purchase",0)) + "</td>"
        cat_html += '<td class="number-highlight">' + fmt_money(c.get("total_sale",0)) + "</td>"
        cat_html += "<td>" + profit_color(p) + "</td></tr>"

    # Low stock
    low_html = ""
    for item in low_items[:5]:
        low_html += "<tr><td>" + str(item["name"]) + "</td>"
        low_html += "<td>" + stock_badge(item["stock_quantity"]) + "</td>"
        low_html += '<td><a href="/addqty/' + str(item["id"]) + '" class="action-link">📦 Restock</a></td></tr>'

    # Top items
    top_html = ""
    for t in top_items:
        top_html += "<tr><td>" + str(t["item_name"]) + "</td>"
        top_html += '<td class="number-highlight">' + str(t["total_sold"]) + "</td>"
        top_html += '<td class="number-highlight">' + fmt_money(t["total_revenue"]) + "</td>"
        top_html += "<td>" + profit_color(t["total_profit"]) + "</td></tr>"

    low_section = '<table><thead><tr><th>Item</th><th>Stock</th><th>Action</th></tr></thead><tbody>' + low_html + '</tbody></table>' if low_html else '<div class="empty-state"><div class="icon">✅</div><h3>All Good!</h3></div>'
    top_section = '<table><thead><tr><th>Item</th><th>Sold</th><th>Revenue</th><th>Profit</th></tr></thead><tbody>' + top_html + '</tbody></table>' if top_html else '<div class="empty-state"><div class="icon">📊</div><h3>No Sales Yet</h3></div>'
    cat_section = cat_html if cat_html else '<tr><td colspan="6" style="text-align:center;color:var(--text-secondary);">No categories</td></tr>'

    body = """
    <div class="page-header">
        <div><h1>📊 Dashboard</h1><span class="breadcrumb">Home / Dashboard</span></div>
        <div><a href="/sell" class="btn btn-primary">🛒 Quick Sell</a> <a href="/loans" class="btn btn-warning" style="margin-left:8px;">🏦 Loans</a></div>
    </div>

    <div class="stats-grid">
        <div class="stat-card blue animate-fade delay-1"><div class="stat-icon">📦</div><div class="stat-value">""" + fmt_number(inv["total_qty"]) + """</div><div class="stat-label">Total Stock</div></div>
        <div class="stat-card green animate-fade delay-2"><div class="stat-icon">💰</div><div class="stat-value">""" + fmt_money(sales_sum["total_sales"]) + """</div><div class="stat-label">Total Revenue</div></div>
        <div class="stat-card purple animate-fade delay-3"><div class="stat-icon">📈</div><div class="stat-value">""" + fmt_money(profit_data["net_profit"]) + """</div><div class="stat-label">Net Profit</div></div>
        <div class="stat-card yellow animate-fade delay-4"><div class="stat-icon">🛒</div><div class="stat-value">""" + fmt_number(today_sum["total_qty"]) + """</div><div class="stat-label">Today Sales</div></div>
        <div class="stat-card red animate-fade delay-5"><div class="stat-icon">🏦</div><div class="stat-value">""" + fmt_money(loan_sum["total_remaining"]) + """</div><div class="stat-label">Loan Outstanding</div></div>
        <div class="stat-card cyan animate-fade delay-6"><div class="stat-icon">💸</div><div class="stat-value">""" + fmt_money(total_exp) + """</div><div class="stat-label">Total Expenses</div></div>
    </div>

    <div class="card">
        <h2>📅 Today's Summary</h2>
        <div class="stats-grid">
            <div class="stat-card green"><div class="stat-value">""" + fmt_money(today_sum["total_sales"]) + """</div><div class="stat-label">Today Revenue</div></div>
            <div class="stat-card purple"><div class="stat-value">""" + fmt_money(today_sum["total_profit"]) + """</div><div class="stat-label">Today Profit</div></div>
            <div class="stat-card blue"><div class="stat-value">""" + fmt_money(today_cash) + """</div><div class="stat-label">💵 Cash Today</div></div>
            <div class="stat-card yellow"><div class="stat-value">""" + fmt_money(today_credit) + """</div><div class="stat-label">💳 Credit Today</div></div>
            <div class="stat-card red"><div class="stat-value">""" + fmt_money(today_loan_amt) + """</div><div class="stat-label">🏦 Loan Today</div></div>
            <div class="stat-card cyan"><div class="stat-value">""" + fmt_money(today_exp) + """</div><div class="stat-label">💸 Expenses Today</div></div>
        </div>
    </div>

    <div class="grid-2">
        <div class="card">
            <h2>🏪 Inventory Overview</h2>
            <table>
                <tr><td>Total Items</td><td class="number-highlight">""" + str(stats["total_items"]) + """</td></tr>
                <tr><td>Categories</td><td class="number-highlight">""" + str(stats["total_categories"]) + """</td></tr>
                <tr><td>Purchase Value</td><td class="number-highlight">""" + fmt_money(inv["total_purchase"]) + """</td></tr>
                <tr><td>Sale Value</td><td class="number-highlight">""" + fmt_money(inv["total_sale"]) + """</td></tr>
                <tr><td>Expected Profit</td><td>""" + profit_color(inv["expected_profit"]) + """</td></tr>
                <tr><td>Out of Stock</td><td><span class="badge badge-danger">""" + str(stats["out_of_stock"]) + """</span></td></tr>
                <tr><td>Low Stock</td><td><span class="badge badge-warning">""" + str(stats["low_stock"]) + """</span></td></tr>
            </table>
        </div>
        <div class="card">
            <h2>💰 Profit & Loss</h2>
            <table>
                <tr><td>Total Revenue</td><td class="number-highlight">""" + fmt_money(sales_sum["total_sales"]) + """</td></tr>
                <tr><td>Gross Profit</td><td>""" + profit_color(profit_data["total_gain"]) + """</td></tr>
                <tr><td>Net Sales Profit</td><td>""" + profit_color(profit_data["net_profit"]) + """</td></tr>
                <tr><td>Total Expenses</td><td class="profit-negative">""" + fmt_money(total_exp) + """</td></tr>
                <tr><td><strong>Net After Expenses</strong></td><td><strong>""" + profit_color(net_after_expenses) + """</strong></td></tr>
                <tr><td>Loan Outstanding</td><td class="profit-negative">""" + fmt_money(loan_sum["total_remaining"]) + """</td></tr>
                <tr><td>Transactions</td><td class="number-highlight">""" + str(profit_data["total_transactions"]) + """</td></tr>
            </table>
        </div>
    </div>

    <div class="grid-2">
        <div class="card"><h2>⚠️ Low Stock Alert</h2>""" + low_section + """<br><a href="/low-stock" class="btn btn-warning btn-sm">View All →</a></div>
        <div class="card"><h2>🏆 Top Selling Items</h2>""" + top_section + """<br><a href="/top-items" class="btn btn-info btn-sm">View All →</a></div>
    </div>

    <div class="card">
        <h2>📂 Category Summary</h2>
        <table><thead><tr><th>Category</th><th>Items</th><th>Qty</th><th>Purchase</th><th>Sale</th><th>Profit</th></tr></thead>
        <tbody>""" + cat_section + """</tbody></table>
    </div>
    """
    return render_page("Dashboard", body, active="dashboard")


# =====================================================
# INVENTORY PAGE
# =====================================================

@app.route("/inventory")
def view_inventory():
    search = request.query.get("search","").strip()
    category_filter = request.query.get("category","").strip()
    vendor_filter = request.query.get("vendor","").strip()

    if search: items = inventory.search_items(search)
    elif category_filter: items = inventory.search_by_category(category_filter)
    elif vendor_filter: items = inventory.search_by_vendor(vendor_filter)
    else: items = inventory.get_all_items()

    try: categories = inventory.get_all_categories()
    except: categories = []
    try: vendors_list = inventory.get_all_vendors_list()
    except: vendors_list = []
    try: inv_stats = inventory.get_inventory_stats()
    except: inv_stats = {"total_items":0,"total_categories":0,"out_of_stock":0,"low_stock":0,"total_vendors":0}

    cat_filters = '<a href="/inventory" class="btn btn-sm ' + ('btn-primary' if not category_filter else 'btn-info') + '">All</a> '
    for cat in categories:
        active_cls = 'btn-primary' if category_filter == cat else 'btn-info'
        cat_filters += '<a href="/inventory?category=' + str(cat) + '" class="btn btn-sm ' + active_cls + '" style="margin:2px;">' + str(cat) + '</a> '

    rows = ""
    for i in items:
        profit_per = float(i.get("selling_price",0)) - float(i.get("purchase_price",0))
        total_profit = profit_per * int(i.get("stock_quantity",0))
        item_name = safe_str(i.get("name",""))
        item_id = str(i.get("id",0))
        rows += "<tr>"
        rows += "<td><strong>" + str(i.get("name","")) + "</strong>"
        if i.get("date_added"):
            rows += '<br><small style="color:var(--text-secondary);">Added: ' + str(i.get("date_added",""))[:10] + '</small>'
        rows += "</td>"
        rows += '<td><span class="badge badge-info">' + str(i.get("category","")) + "</span></td>"
        rows += "<td>" + str(i.get("vendor","") or "-") + "</td>"
        rows += "<td>" + stock_badge(i.get("stock_quantity",0)) + "</td>"
        rows += '<td class="number-highlight">' + fmt_money(i.get("purchase_price",0)) + "</td>"
        rows += '<td class="number-highlight">' + fmt_money(i.get("selling_price",0)) + "</td>"
        rows += "<td>" + profit_color(profit_per) + "</td>"
        rows += "<td>"
        rows += '<a href="/sell?item_id=' + item_id + '" class="action-link success" title="Sell">🛒</a> '
        rows += '<a href="/item-details/' + item_id + '" class="action-link" title="Details">📊</a> '
        rows += '<a href="/edit/' + item_id + '" class="action-link" title="Edit">✏️</a> '
        rows += '<a href="/addqty/' + item_id + '" class="action-link" title="Restock">📦</a> '
        rows += "<a href=\"javascript:void(0)\" onclick=\"confirmDelete('/delete/" + item_id + "', '" + item_name + "')\" class=\"action-link danger\" title=\"Delete\">🗑️</a>"
        rows += "</td></tr>"

    if not rows:
        rows = '<tr><td colspan="8"><div class="empty-state"><div class="icon">📦</div><h3>No Items</h3></div></td></tr>'

    cat_datalist = "".join(['<option value="' + str(c) + '">' for c in categories])
    vendor_datalist = "".join(['<option value="' + str(v) + '">' for v in vendors_list])

    body = """
    <div class="page-header">
        <div><h1>📦 Inventory</h1><span class="breadcrumb">Home / Inventory (""" + str(len(items)) + """)</span></div>
        <div><a href="#add-form" class="btn btn-primary">+ Add Item</a></div>
    </div>

    <div class="stats-grid">
        <div class="stat-card blue"><div class="stat-value">""" + str(inv_stats["total_items"]) + """</div><div class="stat-label">Products</div></div>
        <div class="stat-card green"><div class="stat-value">""" + str(inv_stats["total_categories"]) + """</div><div class="stat-label">Categories</div></div>
        <div class="stat-card red"><div class="stat-value">""" + str(inv_stats["out_of_stock"]) + """</div><div class="stat-label">Out of Stock</div></div>
        <div class="stat-card yellow"><div class="stat-value">""" + str(inv_stats["low_stock"]) + """</div><div class="stat-label">Low Stock</div></div>
    </div>

    <div class="card"><h3>🏷️ Filter by Category</h3><div style="margin-top:10px;">""" + cat_filters + """</div></div>

    <div class="search-container"><span class="search-icon">🔍</span><input type="text" id="inventorySearch" placeholder="Search items..."></div>

    <div class="card">
        <h2>📋 All Items</h2>
        <div style="overflow-x:auto;">
        <table id="inventoryTable">
            <thead><tr><th>Name</th><th>Category</th><th>Vendor</th><th>Stock</th><th>Purchase</th><th>Selling</th><th>Profit/Unit</th><th>Actions</th></tr></thead>
            <tbody>""" + rows + """</tbody>
        </table></div>
    </div>

    <div class="card" id="add-form">
        <h2>➕ Add New Item</h2>
        <form method="post" action="/add">
            <div class="form-row">
                <div class="form-group"><label>Name</label><input name="name" placeholder="Item name" required></div>
                <div class="form-group"><label>Category</label><input name="category" placeholder="Category" required list="cat-list"><datalist id="cat-list">""" + cat_datalist + """</datalist></div>
                <div class="form-group"><label>Vendor</label><input name="vendor" placeholder="Vendor" list="vendor-list"><datalist id="vendor-list">""" + vendor_datalist + """</datalist></div>
            </div>
            <div class="form-row">
                <div class="form-group"><label>Quantity</label><input name="qty" type="number" min="0" placeholder="0" required></div>
                <div class="form-group"><label>Purchase Price</label><input name="purchase" type="number" step="0.01" min="0" placeholder="0.00" required></div>
                <div class="form-group"><label>Selling Price</label><input name="selling" type="number" step="0.01" min="0" placeholder="0.00" required></div>
            </div>
            <button type="submit" class="btn btn-primary" style="margin-top:10px;">➕ Add Item</button>
        </form>
    </div>
    """
    return render_page("Inventory", body, active="inventory")


@app.post("/add")
def add_item():
    inventory.add_item(
        request.forms.get("name"), request.forms.get("category"),
        request.forms.get("vendor"), request.forms.get("qty"),
        request.forms.get("purchase"), request.forms.get("selling")
    )
    try: logger.log_action("ADD_ITEM", "Added: " + str(request.forms.get("name")))
    except: pass
    redirect("/inventory")


@app.route("/delete/<id:int>")
def delete_item(id):
    item = inventory.get_item_by_id(id)
    name = item["name"] if item else "Unknown"
    inventory.delete_item(id)
    try: logger.log_action("DELETE_ITEM", "Deleted: " + name)
    except: pass
    redirect("/inventory")


@app.route("/addqty/<id:int>")
def add_qty_form(id):
    item = inventory.get_item_by_id(id)
    if not item: redirect("/inventory"); return
    body = """
    <div class="page-header"><h1>📦 Add Stock</h1></div>
    <div class="card" style="max-width:500px;">
        <h2>📦 """ + str(item["name"]) + """</h2>
        <p style="color:var(--text-secondary);margin-bottom:20px;">Current: """ + stock_badge(item["stock_quantity"]) + """</p>
        <form method="post" action="/addqty/""" + str(id) + """">
            <div class="form-group"><label>Quantity to Add</label><input name="qty" type="number" min="1" required autofocus></div>
            <button type="submit" class="btn btn-success">📦 Add Stock</button>
            <a href="/inventory" class="btn btn-info" style="margin-left:10px;">← Cancel</a>
        </form>
    </div>"""
    return render_page("Add Stock", body, active="inventory")


@app.post("/addqty/<id:int>")
def add_qty(id):
    qty = int(request.forms.get("qty"))
    inventory.update_quantity(id, qty)
    try: logger.log_action("ADD_STOCK", "Added " + str(qty) + " to #" + str(id))
    except: pass
    redirect("/inventory")


@app.route("/edit/<id:int>")
def edit_form(id):
    item = inventory.get_item_by_id(id)
    if not item: redirect("/inventory"); return
    body = """
    <div class="page-header"><h1>✏️ Edit Item</h1></div>
    <div class="card" style="max-width:600px;">
        <h2>✏️ """ + str(item["name"]) + """</h2>
        <form method="post" action="/edit/""" + str(id) + """">
            <div class="form-row">
                <div class="form-group"><label>Name</label><input name="name" value=\"""" + safe_str(item["name"]) + """\" required></div>
                <div class="form-group"><label>Category</label><input name="category" value=\"""" + safe_str(item["category"]) + """\"></div>
            </div>
            <div class="form-group"><label>Vendor</label><input name="vendor" value=\"""" + safe_str(item.get("vendor","") or "") + """\"></div>
            <div class="form-row">
                <div class="form-group"><label>Purchase Price</label><input name="purchase" type="number" step="0.01" value=\"""" + str(item["purchase_price"]) + """\"></div>
                <div class="form-group"><label>Selling Price</label><input name="selling" type="number" step="0.01" value=\"""" + str(item["selling_price"]) + """\"></div>
            </div>
            <button type="submit" class="btn btn-primary">💾 Save</button>
            <a href="/inventory" class="btn btn-info" style="margin-left:10px;">← Cancel</a>
        </form>
    </div>"""
    return render_page("Edit Item", body, active="inventory")


@app.post("/edit/<id:int>")
def edit_item(id):
    inventory.update_item(id, request.forms.get("name"), request.forms.get("category"),
                          request.forms.get("vendor"), request.forms.get("purchase"),
                          request.forms.get("selling"))
    try: logger.log_action("EDIT_ITEM", "Edited #" + str(id))
    except: pass
    redirect("/inventory")


# =====================================================
# ITEM FULL DETAILS PAGE
# =====================================================

@app.route("/item-details/<id:int>")
def item_details_page(id):
    data = inventory.get_item_full_details(id)
    if not data: redirect("/inventory"); return

    item = data["item"]
    summary = data["sales_summary"]
    stock_hist = data["stock_history"]
    sales_hist = data["sales_history"]
    payment_break = data["payment_breakdown"]
    daily_sales = data["daily_sales"]
    loan_hist = data["loan_history"]

    # Stock history rows
    sh_rows = ""
    for sh in stock_hist[:20]:
        action_type = str(sh.get("action_type",""))
        if action_type in ("SOLD","LOAN"):
            badge = '<span class="badge badge-danger">' + action_type + '</span>'
        elif action_type in ("ADDED","RESTOCK"):
            badge = '<span class="badge badge-success">' + action_type + '</span>'
        else:
            badge = '<span class="badge badge-info">' + action_type + '</span>'
        sh_rows += "<tr><td>" + badge + "</td>"
        sh_rows += '<td class="number-highlight">' + str(sh.get("quantity_change",0)) + "</td>"
        sh_rows += "<td>" + str(sh.get("old_quantity",0)) + " → " + str(sh.get("new_quantity",0)) + "</td>"
        sh_rows += "<td>" + str(sh.get("reference","")) + "</td>"
        sh_rows += "<td>" + str(sh.get("created_at",""))[:16] + "</td></tr>"

    # Sales rows
    s_rows = ""
    for s in sales_hist[:20]:
        total_line = float(s.get("sale_price",0)) * int(s.get("quantity",0))
        s_rows += "<tr><td>" + str(s.get("customer_name","") or "Walk-in") + "</td>"
        s_rows += '<td class="number-highlight">' + str(s.get("quantity",0)) + "</td>"
        s_rows += '<td class="number-highlight">' + fmt_money(s.get("sale_price",0)) + "</td>"
        s_rows += '<td class="number-highlight">' + fmt_money(total_line) + "</td>"
        s_rows += "<td>" + profit_color(s.get("profit",0)) + "</td>"
        s_rows += "<td>" + payment_badge(s.get("payment_method","CASH")) + "</td>"
        s_rows += "<td>" + str(s.get("created_at",""))[:16] + "</td></tr>"

    # Payment breakdown
    pb_rows = ""
    for pb in payment_break:
        pb_rows += "<tr><td>" + payment_badge(pb.get("payment_method","")) + "</td>"
        pb_rows += '<td class="number-highlight">' + str(pb.get("count",0)) + "</td>"
        pb_rows += '<td class="number-highlight">' + fmt_money(pb.get("total",0)) + "</td></tr>"

    # Daily sales
    ds_rows = ""
    for ds in daily_sales[:15]:
        ds_rows += "<tr><td>" + str(ds.get("sale_date","")) + "</td>"
        ds_rows += '<td class="number-highlight">' + str(ds.get("qty",0)) + "</td>"
        ds_rows += '<td class="number-highlight">' + fmt_money(ds.get("revenue",0)) + "</td>"
        ds_rows += "<td>" + profit_color(ds.get("profit",0)) + "</td></tr>"

    # Loan rows
    l_rows = ""
    for l in loan_hist:
        l_rows += "<tr><td>" + str(l.get("customer_name","")) + "</td>"
        l_rows += '<td class="number-highlight">' + str(l.get("quantity",0)) + "</td>"
        l_rows += '<td class="number-highlight">' + fmt_money(l.get("total_amount",0)) + "</td>"
        l_rows += '<td class="number-highlight">' + fmt_money(l.get("amount_remaining",0)) + "</td>"
        l_rows += "<td>" + loan_status_badge(l.get("status","")) + "</td></tr>"

    body = """
    <div class="page-header">
        <div><h1>📊 """ + str(item["name"]) + """</h1><span class="breadcrumb">Inventory / Item Details</span></div>
        <div>
            <a href="/sell?item_id=""" + str(id) + """" class="btn btn-success">🛒 Sell</a>
            <a href="/addqty/""" + str(id) + """" class="btn btn-primary" style="margin-left:8px;">📦 Restock</a>
        </div>
    </div>

    <div class="stats-grid">
        <div class="stat-card blue"><div class="stat-value">""" + str(item.get("stock_quantity",0)) + """</div><div class="stat-label">Current Stock</div></div>
        <div class="stat-card green"><div class="stat-value">""" + str(summary.get("total_sold",0)) + """</div><div class="stat-label">Total Sold</div></div>
        <div class="stat-card purple"><div class="stat-value">""" + fmt_money(summary.get("total_revenue",0)) + """</div><div class="stat-label">Revenue</div></div>
        <div class="stat-card yellow"><div class="stat-value">""" + fmt_money(summary.get("total_profit",0)) + """</div><div class="stat-label">Profit</div></div>
    </div>

    <div class="card">
        <h2>📋 Item Info</h2>
        <table>
            <tr><td>Category</td><td><span class="badge badge-info">""" + str(item.get("category","")) + """</span></td></tr>
            <tr><td>Vendor</td><td>""" + str(item.get("vendor","") or "-") + """</td></tr>
            <tr><td>Purchase Price</td><td class="number-highlight">""" + fmt_money(item.get("purchase_price",0)) + """</td></tr>
            <tr><td>Selling Price</td><td class="number-highlight">""" + fmt_money(item.get("selling_price",0)) + """</td></tr>
            <tr><td>Profit/Unit</td><td>""" + profit_color(float(item.get("selling_price",0)) - float(item.get("purchase_price",0))) + """</td></tr>
            <tr><td>Total Added</td><td class="number-highlight">""" + str(item.get("total_added",0) or 0) + """</td></tr>
            <tr><td>Total Sold</td><td class="number-highlight">""" + str(item.get("total_sold",0) or 0) + """</td></tr>
            <tr><td>Date Added</td><td>""" + str(item.get("date_added","") or "-") + """</td></tr>
            <tr><td>Last Updated</td><td>""" + str(item.get("last_updated","") or "-") + """</td></tr>
            <tr><td>Transactions</td><td class="number-highlight">""" + str(summary.get("total_transactions",0)) + """</td></tr>
        </table>
    </div>

    <div class="grid-2">
        <div class="card"><h2>💳 Payment Breakdown</h2>
            <table><thead><tr><th>Method</th><th>Count</th><th>Amount</th></tr></thead>
            <tbody>""" + (pb_rows if pb_rows else '<tr><td colspan="3" style="text-align:center;color:var(--text-secondary);">No data</td></tr>') + """</tbody></table>
        </div>
        <div class="card"><h2>📅 Daily Sales</h2>
            <table><thead><tr><th>Date</th><th>Qty</th><th>Revenue</th><th>Profit</th></tr></thead>
            <tbody>""" + (ds_rows if ds_rows else '<tr><td colspan="4" style="text-align:center;color:var(--text-secondary);">No data</td></tr>') + """</tbody></table>
        </div>
    </div>

    <div class="card"><h2>📦 Stock History</h2>
        <table><thead><tr><th>Action</th><th>Change</th><th>Old → New</th><th>Reference</th><th>Date</th></tr></thead>
        <tbody>""" + (sh_rows if sh_rows else '<tr><td colspan="5" style="text-align:center;color:var(--text-secondary);">No history</td></tr>') + """</tbody></table>
    </div>

    <div class="card"><h2>💰 Sales Records</h2>
        <table><thead><tr><th>Customer</th><th>Qty</th><th>Price</th><th>Total</th><th>Profit</th><th>Payment</th><th>Date</th></tr></thead>
        <tbody>""" + (s_rows if s_rows else '<tr><td colspan="7" style="text-align:center;color:var(--text-secondary);">No sales</td></tr>') + """</tbody></table>
    </div>

    """ + ('<div class="card"><h2>🏦 Loan Records</h2><table><thead><tr><th>Customer</th><th>Qty</th><th>Amount</th><th>Remaining</th><th>Status</th></tr></thead><tbody>' + l_rows + '</tbody></table></div>' if l_rows else '') + """

    <a href="/inventory" class="btn btn-info">← Back to Inventory</a>
    """
    return render_page("Item Details", body, active="inventory")


# =====================================================
# SELL ITEM PAGE (Cash/Credit/Loan/Online)
# =====================================================

@app.route("/sell")
def sell_page():
    items = inventory.get_all_items()
    preselect_id = request.query.get("item_id","")

    options = '<option value="">-- Choose Item --</option>'
    for i in items:
        if i.get("stock_quantity",0) > 0:
            selected = " selected" if str(i["id"]) == str(preselect_id) else ""
            options += '<option value="' + str(i["id"]) + '"'
            options += ' data-price="' + str(i["selling_price"]) + '"'
            options += ' data-purchase="' + str(i["purchase_price"]) + '"'
            options += ' data-stock="' + str(i["stock_quantity"]) + '"'
            options += selected + '>'
            options += str(i["name"]) + ' (Stock: ' + str(i["stock_quantity"]) + ') - ' + fmt_money(i["selling_price"])
            options += '</option>'

    body = """
    <div class="page-header"><h1>🛒 Sell Item</h1><span class="breadcrumb">Home / Sell</span></div>
    <div class="card" style="max-width:700px;">
        <h2>🛒 New Sale</h2>
        <form method="post" action="/sell">
            <div class="form-group"><label>Select Item</label>
                <select name="item_id" id="item_select" onchange="updateSaleFields()" required>""" + options + """</select>
            </div>
            <div id="stock_info" style="margin-bottom:15px;color:var(--accent-cyan);"></div>
            <div class="form-row">
                <div class="form-group"><label>Quantity</label><input name="qty" id="sale_qty_input" type="number" min="1" value="1" required oninput="calcTotal();calcProfit();"></div>
                <div class="form-group"><label>Sale Price (per unit)</label><input name="sale_price" id="sale_price_input" type="number" step="0.01" required oninput="calcTotal();calcProfit();"></div>
            </div>
            <div class="form-row">
                <div class="form-group"><label>Payment Method</label>
                    <select name="payment_method">
                        <option value="CASH">💵 Cash</option>
                        <option value="CREDIT">💳 Credit</option>
                        <option value="ONLINE">📱 Online</option>
                        <option value="CHEQUE">📄 Cheque</option>
                    </select>
                </div>
                <div class="form-group"><label>Customer Name</label><input name="customer_name" placeholder="Optional"></div>
                <div class="form-group"><label>Customer Phone</label><input name="customer_phone" placeholder="Optional"></div>
            </div>
            <div class="form-group"><label>Notes</label><input name="notes" placeholder="Optional notes"></div>
            <input type="hidden" id="purchase_price_hidden" value="">
            <div id="sale_total_preview" style="font-size:18px;font-weight:700;margin:15px 0;color:var(--accent-cyan);"></div>
            <div id="profit_preview" style="font-size:16px;font-weight:600;margin-bottom:15px;"></div>
            <button type="submit" class="btn btn-success" style="font-size:16px;padding:12px 30px;">✅ Complete Sale</button>
        </form>
    </div>
    <div class="card" style="margin-top:16px;">
        <p>💡 For <strong>Loan/Credit sales</strong> use <a href="/loans" class="action-link">🏦 Loans</a> for tracking payments.</p>
    </div>
    """
    return render_page("Sell Item", body, active="sell")


@app.post("/sell")
def do_sell():
    item_id = int(request.forms.get("item_id"))
    qty = int(request.forms.get("qty"))
    sale_price = float(request.forms.get("sale_price"))
    customer_name = request.forms.get("customer_name","")
    customer_phone = request.forms.get("customer_phone","")
    payment_method = request.forms.get("payment_method","CASH")
    notes = request.forms.get("notes","")

    result = sales.sell_item(item_id, qty, sale_price, customer_name,
                             customer_phone, payment_method, notes)

    if result is True:
        try: logger.log_action("SELL_ITEM", payment_method + " sale: " + str(qty) + "x #" + str(item_id))
        except: pass
        redirect("/sales")
    else:
        body = '<div class="page-header"><h1>❌ Sale Failed</h1></div>'
        body += '<div class="alert alert-danger">⚠️ ' + str(result) + '</div>'
        body += '<a href="/sell" class="btn btn-primary">← Try Again</a>'
        return render_page("Sale Error", body, active="sell")


# =====================================================
# SALES HISTORY
# =====================================================

@app.route("/sales")
def sales_page():
    date_filter = request.query.get("date","").strip()
    search_query = request.query.get("search","").strip()

    if search_query: all_sales = sales.search_sales(search_query)
    elif date_filter == "today":
        try: all_sales = sales.get_today_sales()
        except: all_sales = sales.get_all_sales()
    elif date_filter == "week":
        try: all_sales = sales.get_week_sales()
        except: all_sales = sales.get_all_sales()
    elif date_filter == "month":
        try: all_sales = sales.get_month_sales()
        except: all_sales = sales.get_all_sales()
    else: all_sales = sales.get_all_sales()

    summary = sales.get_sales_summary()
    try: today_sum = sales.get_today_summary()
    except: today_sum = {"total_qty":0,"total_sales":0,"total_profit":0}
    try: pay_sum = sales.get_payment_method_summary()
    except: pay_sum = []

    rows = ""
    for s in all_sales:
        total = float(s.get("sale_price",0)) * int(s.get("quantity",0))
        rows += "<tr>"
        rows += "<td><strong>" + str(s.get("item_name","")) + "</strong></td>"
        rows += '<td class="number-highlight">' + str(s.get("quantity",0)) + "</td>"
        rows += '<td class="number-highlight">' + fmt_money(s.get("sale_price",0)) + "</td>"
        rows += '<td class="number-highlight">' + fmt_money(total) + "</td>"
        rows += "<td>" + profit_color(s.get("profit",0)) + "</td>"
        rows += "<td>" + payment_badge(s.get("payment_method","CASH")) + "</td>"
        rows += "<td>" + str(s.get("customer_name","") or "Walk-in") + "</td>"
        rows += "<td>" + str(s.get("created_at",""))[:16] + "</td>"
        rows += '<td><a href="javascript:void(0)" onclick="confirmDelete(\'/delete-sale/' + str(s.get("id",0)) + '\',\'Sale #' + str(s.get("id",0)) + '\')" class="action-link danger">↩️</a></td>'
        rows += "</tr>"

    if not rows:
        rows = '<tr><td colspan="9"><div class="empty-state"><div class="icon">💰</div><h3>No Sales</h3></div></td></tr>'

    # Payment method summary
    pay_rows = ""
    for p in pay_sum:
        pay_rows += "<tr><td>" + payment_badge(p.get("payment_method","")) + "</td>"
        pay_rows += '<td class="number-highlight">' + str(p.get("count",0)) + "</td>"
        pay_rows += '<td class="number-highlight">' + fmt_money(p.get("total_amount",0)) + "</td>"
        pay_rows += "<td>" + profit_color(p.get("total_profit",0)) + "</td></tr>"

    tab_all = " active" if not date_filter else ""
    tab_today = " active" if date_filter == "today" else ""
    tab_week = " active" if date_filter == "week" else ""
    tab_month = " active" if date_filter == "month" else ""

    body = """
    <div class="page-header">
        <div><h1>💰 Sales History</h1><span class="breadcrumb">Home / Sales (""" + str(len(all_sales)) + """)</span></div>
        <div><a href="/sell" class="btn btn-primary">🛒 New Sale</a></div>
    </div>

    <div class="stats-grid">
        <div class="stat-card green"><div class="stat-icon">💰</div><div class="stat-value">""" + fmt_money(summary["total_sales"]) + """</div><div class="stat-label">Total Revenue</div></div>
        <div class="stat-card purple"><div class="stat-icon">📈</div><div class="stat-value">""" + fmt_money(summary["total_profit"]) + """</div><div class="stat-label">Total Profit</div></div>
        <div class="stat-card blue"><div class="stat-icon">📊</div><div class="stat-value">""" + fmt_number(summary["total_qty"]) + """</div><div class="stat-label">Items Sold</div></div>
        <div class="stat-card yellow"><div class="stat-icon">📅</div><div class="stat-value">""" + fmt_money(today_sum["total_sales"]) + """</div><div class="stat-label">Today Revenue</div></div>
    </div>

    """ + ('<div class="card"><h2>💳 Payment Method Summary</h2><table><thead><tr><th>Method</th><th>Count</th><th>Amount</th><th>Profit</th></tr></thead><tbody>' + pay_rows + '</tbody></table></div>' if pay_rows else '') + """

    <div class="tabs">
        <a href="/sales" class=\"""" + tab_all.strip() + """">All</a>
        <a href="/sales?date=today" class=\"""" + tab_today.strip() + """">📅 Today</a>
        <a href="/sales?date=week" class=\"""" + tab_week.strip() + """">📅 Week</a>
        <a href="/sales?date=month" class=\"""" + tab_month.strip() + """">📅 Month</a>
    </div>

    <div class="search-container"><span class="search-icon">🔍</span><input type="text" id="salesSearch" placeholder="Search sales..."></div>

    <div class="card"><h2>📋 Sales Records</h2><div style="overflow-x:auto;">
        <table id="salesTable"><thead><tr><th>Item</th><th>Qty</th><th>Price</th><th>Total</th><th>Profit</th><th>Payment</th><th>Customer</th><th>Date</th><th>Action</th></tr></thead>
        <tbody>""" + rows + """</tbody></table></div>
    </div>
    """
    return render_page("Sales", body, active="sales")


@app.route("/delete-sale/<id:int>")
def delete_sale_route(id):
    sales.delete_sale(id)
    try: logger.log_action("REVERSE_SALE", "Reversed sale #" + str(id))
    except: pass
    redirect("/sales")


# =====================================================
# LOANS PAGE
# =====================================================

@app.route("/loans")
def loans_page():
    status_filter = request.query.get("status","").strip()
    search_q = request.query.get("search","").strip()

    if search_q: all_loans = loans.search_loans(search_q)
    elif status_filter: all_loans = loans.get_all_loans(status_filter)
    else: all_loans = loans.get_all_loans()

    try: loan_sum = loans.get_loan_summary()
    except: loan_sum = {"total_loans":0,"pending_count":0,"partial_count":0,"paid_count":0,"total_loan_amount":0,"total_recovered":0,"total_remaining":0,"overdue_count":0,"overdue_amount":0,"recovery_rate":0}

    items = inventory.get_all_items()
    options = '<option value="">-- Select Item --</option>'
    for i in items:
        if i.get("stock_quantity",0) > 0:
            options += '<option value="' + str(i["id"]) + '">' + str(i["name"]) + ' (Stock: ' + str(i["stock_quantity"]) + ') - ' + fmt_money(i["selling_price"]) + '</option>'

    rows = ""
    for l in all_loans:
        rows += "<tr>"
        rows += "<td><strong>" + str(l.get("customer_name","")) + "</strong>"
        rows += "<br><small>" + str(l.get("customer_phone","") or "") + "</small></td>"
        rows += "<td>" + str(l.get("item_name","")) + "</td>"
        rows += '<td class="number-highlight">' + str(l.get("quantity",0)) + "</td>"
        rows += '<td class="number-highlight">' + fmt_money(l.get("total_amount",0)) + "</td>"
        rows += '<td class="number-highlight">' + fmt_money(l.get("amount_paid",0)) + "</td>"
        rows += '<td class="number-highlight profit-negative">' + fmt_money(l.get("amount_remaining",0)) + "</td>"
        rows += "<td>" + loan_status_badge(l.get("status","")) + "</td>"
        rows += "<td>" + str(l.get("loan_date",""))[:10] + "</td>"
        rows += "<td>"
        if l.get("status") != "PAID":
            rows += '<a href="/loan-pay/' + str(l["id"]) + '" class="action-link success">💵 Pay</a> '
            rows += '<a href="/loan-mark-paid/' + str(l["id"]) + '" class="action-link" title="Mark Paid">✅</a> '
        rows += '<a href="/loan-details/' + str(l["id"]) + '" class="action-link">📋</a> '
        rows += "<a href=\"javascript:void(0)\" onclick=\"confirmDelete('/delete-loan/" + str(l["id"]) + "','Loan #" + str(l["id"]) + "')\" class=\"action-link danger\">🗑️</a>"
        rows += "</td></tr>"

    if not rows:
        rows = '<tr><td colspan="10"><div class="empty-state"><div class="icon">🏦</div><h3>No Loans</h3></div></td></tr>'

    tab_all = " active" if not status_filter else ""
    tab_pending = " active" if status_filter == "PENDING" else ""
    tab_partial = " active" if status_filter == "PARTIAL" else ""
    tab_paid = " active" if status_filter == "PAID" else ""

    body = """
    <div class="page-header">
        <div><h1>🏦 Loans & Credit</h1><span class="breadcrumb">Home / Loans (""" + str(len(all_loans)) + """)</span></div>
    </div>

    <div class="stats-grid">
        <div class="stat-card red"><div class="stat-icon">🏦</div><div class="stat-value">""" + fmt_money(loan_sum["total_remaining"]) + """</div><div class="stat-label">Outstanding</div></div>
        <div class="stat-card green"><div class="stat-icon">💰</div><div class="stat-value">""" + fmt_money(loan_sum["total_recovered"]) + """</div><div class="stat-label">Recovered</div></div>
        <div class="stat-card purple"><div class="stat-icon">📊</div><div class="stat-value">""" + str(loan_sum["recovery_rate"]) + """%</div><div class="stat-label">Recovery Rate</div></div>
        <div class="stat-card yellow"><div class="stat-icon">⏳</div><div class="stat-value">""" + str(loan_sum["pending_count"]) + """</div><div class="stat-label">Pending</div></div>
        <div class="stat-card cyan"><div class="stat-icon">⚡</div><div class="stat-value">""" + str(loan_sum["partial_count"]) + """</div><div class="stat-label">Partial</div></div>
        <div class="stat-card blue"><div class="stat-icon">🚨</div><div class="stat-value">""" + str(loan_sum["overdue_count"]) + """</div><div class="stat-label">Overdue</div></div>
    </div>

    <div class="card">
        <h2>➕ New Loan</h2>
        <form method="post" action="/loans">
            <div class="form-row">
                <div class="form-group"><label>Customer Name *</label><input name="customer_name" required></div>
                <div class="form-group"><label>Phone</label><input name="customer_phone"></div>
            </div>
            <div class="form-row">
                <div class="form-group"><label>Item *</label><select name="item_id" required>""" + options + """</select></div>
                <div class="form-group"><label>Quantity</label><input name="quantity" type="number" min="1" value="1" required></div>
                <div class="form-group"><label>Sale Price</label><input name="sale_price" type="number" step="0.01" required></div>
            </div>
            <div class="form-row">
                <div class="form-group"><label>Amount Paid Now</label><input name="amount_paid" type="number" step="0.01" value="0"></div>
                <div class="form-group"><label>Due Date</label><input name="due_date" type="date"></div>
                <div class="form-group"><label>Notes</label><input name="notes" placeholder="Optional"></div>
            </div>
            <button type="submit" class="btn btn-warning" style="margin-top:10px;">🏦 Create Loan</button>
        </form>
    </div>

    <div class="tabs">
        <a href="/loans" class=\"""" + tab_all.strip() + """">All</a>
        <a href="/loans?status=PENDING" class=\"""" + tab_pending.strip() + """">⏳ Pending</a>
        <a href="/loans?status=PARTIAL" class=\"""" + tab_partial.strip() + """">⚡ Partial</a>
        <a href="/loans?status=PAID" class=\"""" + tab_paid.strip() + """">✅ Paid</a>
    </div>

    <div class="search-container"><span class="search-icon">🔍</span><input type="text" id="loanSearch" placeholder="Search loans..."></div>

    <div class="card"><h2>📋 Loan Records</h2><div style="overflow-x:auto;">
        <table id="loanTable"><thead><tr><th>Customer</th><th>Item</th><th>Qty</th><th>Total</th><th>Paid</th><th>Remaining</th><th>Status</th><th>Date</th><th>Actions</th></tr></thead>
        <tbody>""" + rows + """</tbody></table></div>
    </div>
    """
    return render_page("Loans", body, active="loans")


@app.post("/loans")
def create_loan_route():
    result = loans.create_loan(
        int(request.forms.get("item_id")),
        request.forms.get("quantity"),
        request.forms.get("sale_price"),
        request.forms.get("customer_name"),
        request.forms.get("customer_phone",""),
        request.forms.get("amount_paid","0"),
        request.forms.get("due_date",""),
        request.forms.get("notes","")
    )
    if result is True:
        try: logger.log_action("CREATE_LOAN", "Loan to " + str(request.forms.get("customer_name")))
        except: pass
        redirect("/loans")
    else:
        body = '<div class="page-header"><h1>❌ Loan Failed</h1></div>'
        body += '<div class="alert alert-danger">' + str(result) + '</div>'
        body += '<a href="/loans" class="btn btn-primary">← Back</a>'
        return render_page("Loan Error", body, active="loans")


@app.route("/loan-pay/<id:int>")
def loan_pay_form(id):
    loan = loans.get_loan_by_id(id)
    if not loan: redirect("/loans"); return
    body = """
    <div class="page-header"><h1>💵 Make Payment</h1></div>
    <div class="card" style="max-width:500px;">
        <h2>💵 Payment for """ + str(loan["customer_name"]) + """</h2>
        <p style="color:var(--text-secondary);margin-bottom:20px;">Item: """ + str(loan["item_name"]) + """ | Remaining: <strong class="profit-negative">""" + fmt_money(loan["amount_remaining"]) + """</strong></p>
        <form method="post" action="/loan-pay/""" + str(id) + """">
            <div class="form-group"><label>Amount</label><input name="amount" type="number" step="0.01" max=\"""" + str(loan["amount_remaining"]) + """\" required autofocus></div>
            <div class="form-group"><label>Method</label><select name="payment_method"><option value="CASH">Cash</option><option value="ONLINE">Online</option><option value="CHEQUE">Cheque</option></select></div>
            <div class="form-group"><label>Notes</label><input name="notes" placeholder="Optional"></div>
            <button type="submit" class="btn btn-success">💵 Submit Payment</button>
            <a href="/loans" class="btn btn-info" style="margin-left:10px;">← Cancel</a>
        </form>
    </div>"""
    return render_page("Loan Payment", body, active="loans")


@app.post("/loan-pay/<id:int>")
def loan_pay(id):
    result = loans.make_payment(id, request.forms.get("amount"),
                                 request.forms.get("payment_method","CASH"),
                                 request.forms.get("notes",""))
    if result is True:
        try: logger.log_action("LOAN_PAYMENT", "Payment on loan #" + str(id))
        except: pass
    redirect("/loans")


@app.route("/loan-mark-paid/<id:int>")
def loan_mark_paid(id):
    loans.mark_as_paid(id)
    try: logger.log_action("LOAN_PAID", "Marked loan #" + str(id) + " as paid")
    except: pass
    redirect("/loans")


@app.route("/delete-loan/<id:int>")
def delete_loan_route(id):
    loans.delete_loan(id)
    try: logger.log_action("DELETE_LOAN", "Deleted loan #" + str(id))
    except: pass
    redirect("/loans")


@app.route("/loan-details/<id:int>")
def loan_details_page(id):
    loan = loans.get_loan_by_id(id)
    if not loan: redirect("/loans"); return
    payments = loans.get_loan_payments(id)

    p_rows = ""
    for p in payments:
        p_rows += "<tr><td>" + fmt_money(p.get("amount",0)) + "</td>"
        p_rows += "<td>" + payment_badge(p.get("payment_method","")) + "</td>"
        p_rows += "<td>" + str(p.get("notes","") or "-") + "</td>"
        p_rows += "<td>" + str(p.get("payment_date",""))[:16] + "</td></tr>"

    body = """
    <div class="page-header"><h1>📋 Loan #""" + str(id) + """</h1></div>
    <div class="card">
        <h2>""" + str(loan["customer_name"]) + """ - """ + str(loan["item_name"]) + """</h2>
        <table>
            <tr><td>Customer</td><td><strong>""" + str(loan["customer_name"]) + """</strong></td></tr>
            <tr><td>Phone</td><td>""" + str(loan.get("customer_phone","") or "-") + """</td></tr>
            <tr><td>Item</td><td>""" + str(loan["item_name"]) + """</td></tr>
            <tr><td>Quantity</td><td>""" + str(loan["quantity"]) + """</td></tr>
            <tr><td>Total Amount</td><td class="number-highlight">""" + fmt_money(loan["total_amount"]) + """</td></tr>
            <tr><td>Paid</td><td class="profit-positive">""" + fmt_money(loan["amount_paid"]) + """</td></tr>
            <tr><td>Remaining</td><td class="profit-negative">""" + fmt_money(loan["amount_remaining"]) + """</td></tr>
            <tr><td>Status</td><td>""" + loan_status_badge(loan["status"]) + """</td></tr>
            <tr><td>Loan Date</td><td>""" + str(loan.get("loan_date","")) + """</td></tr>
            <tr><td>Due Date</td><td>""" + str(loan.get("due_date","") or "Not set") + """</td></tr>
            <tr><td>Notes</td><td>""" + str(loan.get("notes","") or "-") + """</td></tr>
        </table>
    </div>
    <div class="card"><h2>💵 Payment History</h2>
        <table><thead><tr><th>Amount</th><th>Method</th><th>Notes</th><th>Date</th></tr></thead>
        <tbody>""" + (p_rows if p_rows else '<tr><td colspan="4" style="text-align:center;color:var(--text-secondary);">No payments</td></tr>') + """</tbody></table>
    </div>
    <a href="/loans" class="btn btn-info">← Back to Loans</a>
    """
    return render_page("Loan Details", body, active="loans")


# =====================================================
# DAILY RECORDS PAGE
# =====================================================

@app.route("/daily-records")
def daily_records_page():
    try: daily = sales.get_daily_records(60)
    except: daily = []
    try: daily_sales_rep = sales.get_daily_report(30)
    except: daily_sales_rep = []
    try: weekly_rep = sales.get_weekly_report(12)
    except: weekly_rep = []
    try: monthly_rep = sales.get_monthly_report(12)
    except: monthly_rep = []

    view = request.query.get("view","daily")

    # Daily records
    dr_rows = ""
    for d in daily:
        net = float(d.get("total_profit",0) or 0) - float(d.get("total_expenses",0) or 0)
        dr_rows += "<tr>"
        dr_rows += "<td><strong>" + str(d.get("record_date","")) + "</strong></td>"
        dr_rows += '<td class="number-highlight">' + str(d.get("items_added",0) or 0) + "</td>"
        dr_rows += '<td class="number-highlight">' + str(d.get("items_sold",0) or 0) + "</td>"
        dr_rows += '<td class="number-highlight">' + fmt_money(d.get("total_sales_amount",0)) + "</td>"
        dr_rows += '<td class="number-highlight">' + fmt_money(d.get("total_purchase_amount",0)) + "</td>"
        dr_rows += "<td>" + profit_color(d.get("total_profit",0)) + "</td>"
        dr_rows += '<td class="profit-negative">' + fmt_money(d.get("total_expenses",0)) + "</td>"
        dr_rows += '<td class="number-highlight">' + fmt_money(d.get("cash_sales",0)) + "</td>"
        dr_rows += '<td class="number-highlight">' + fmt_money(d.get("credit_sales",0)) + "</td>"
        dr_rows += '<td class="number-highlight">' + fmt_money(d.get("loan_sales",0)) + "</td>"
        dr_rows += "<td>" + profit_color(net) + "</td>"
        dr_rows += '<td class="number-highlight">' + str(d.get("transactions_count",0) or 0) + "</td>"
        dr_rows += "</tr>"

    # Daily sales report
    ds_rows = ""
    for ds in daily_sales_rep:
        ds_rows += "<tr><td><strong>" + str(ds.get("sale_date","")) + "</strong></td>"
        ds_rows += '<td class="number-highlight">' + str(ds.get("total_transactions",0)) + "</td>"
        ds_rows += '<td class="number-highlight">' + str(ds.get("total_qty",0)) + "</td>"
        ds_rows += '<td class="number-highlight">' + fmt_money(ds.get("total_sales",0)) + "</td>"
        ds_rows += "<td>" + profit_color(ds.get("total_profit",0)) + "</td>"
        ds_rows += '<td class="number-highlight">' + fmt_money(ds.get("cash_total",0)) + "</td>"
        ds_rows += '<td class="number-highlight">' + fmt_money(ds.get("credit_total",0)) + "</td>"
        ds_rows += '<td class="number-highlight">' + fmt_money(ds.get("loan_total",0)) + "</td></tr>"

    # Weekly report
    w_rows = ""
    for w in weekly_rep:
        w_rows += "<tr><td><strong>" + str(w.get("week","")) + "</strong></td>"
        w_rows += '<td class="number-highlight">' + str(w.get("total_transactions",0)) + "</td>"
        w_rows += '<td class="number-highlight">' + str(w.get("total_qty",0)) + "</td>"
        w_rows += '<td class="number-highlight">' + fmt_money(w.get("total_sales",0)) + "</td>"
        w_rows += "<td>" + profit_color(w.get("total_profit",0)) + "</td></tr>"

    # Monthly report
    m_rows = ""
    for m in monthly_rep:
        m_rows += "<tr><td><strong>" + str(m.get("month","")) + "</strong></td>"
        m_rows += '<td class="number-highlight">' + str(m.get("total_transactions",0)) + "</td>"
        m_rows += '<td class="number-highlight">' + str(m.get("total_qty",0)) + "</td>"
        m_rows += '<td class="number-highlight">' + fmt_money(m.get("total_sales",0)) + "</td>"
        m_rows += "<td>" + profit_color(m.get("total_profit",0)) + "</td></tr>"

    tab_daily = " active" if view == "daily" else ""
    tab_sales = " active" if view == "sales" else ""
    tab_week = " active" if view == "weekly" else ""
    tab_month = " active" if view == "monthly" else ""

    body = """
    <div class="page-header"><h1>📅 Daily Records & Reports</h1><span class="breadcrumb">Reports / Daily Records</span></div>

    <div class="tabs">
        <a href="/daily-records?view=daily" class=\"""" + tab_daily.strip() + """">📅 Comprehensive Daily</a>
        <a href="/daily-records?view=sales" class=\"""" + tab_sales.strip() + """">💰 Daily Sales</a>
        <a href="/daily-records?view=weekly" class=\"""" + tab_week.strip() + """">📊 Weekly</a>
        <a href="/daily-records?view=monthly" class=\"""" + tab_month.strip() + """">📈 Monthly</a>
    </div>
    """

    if view == "daily":
        body += '<div class="card"><h2>📅 Comprehensive Daily Records</h2><div style="overflow-x:auto;"><table><thead><tr><th>Date</th><th>Added</th><th>Sold</th><th>Sales</th><th>Purchase</th><th>Profit</th><th>Expenses</th><th>Cash</th><th>Credit</th><th>Loan</th><th>Net</th><th>Txns</th></tr></thead><tbody>'
        body += dr_rows if dr_rows else '<tr><td colspan="12" style="text-align:center;color:var(--text-secondary);">No records yet</td></tr>'
        body += '</tbody></table></div></div>'
    elif view == "sales":
        body += '<div class="card"><h2>💰 Daily Sales Report</h2><div style="overflow-x:auto;"><table><thead><tr><th>Date</th><th>Txns</th><th>Qty</th><th>Sales</th><th>Profit</th><th>Cash</th><th>Credit</th><th>Loan</th></tr></thead><tbody>'
        body += ds_rows if ds_rows else '<tr><td colspan="8" style="text-align:center;color:var(--text-secondary);">No data</td></tr>'
        body += '</tbody></table></div></div>'
    elif view == "weekly":
        body += '<div class="card"><h2>📊 Weekly Report</h2><table><thead><tr><th>Week</th><th>Txns</th><th>Qty</th><th>Sales</th><th>Profit</th></tr></thead><tbody>'
        body += w_rows if w_rows else '<tr><td colspan="5" style="text-align:center;color:var(--text-secondary);">No data</td></tr>'
        body += '</tbody></table></div>'
    elif view == "monthly":
        body += '<div class="card"><h2>📈 Monthly Report</h2><table><thead><tr><th>Month</th><th>Txns</th><th>Qty</th><th>Sales</th><th>Profit</th></tr></thead><tbody>'
        body += m_rows if m_rows else '<tr><td colspan="5" style="text-align:center;color:var(--text-secondary);">No data</td></tr>'
        body += '</tbody></table></div>'

    return render_page("Daily Records", body, active="daily-records")


# =====================================================
# STOCK HISTORY PAGE
# =====================================================

@app.route("/stock-history")
def stock_history_page():
    try: history = inventory.get_stock_history(limit=200)
    except: history = []

    rows = ""
    for h in history:
        at = str(h.get("action_type",""))
        if at in ("SOLD","LOAN"):
            badge = '<span class="badge badge-danger">' + at + '</span>'
        elif at in ("ADDED","RESTOCK"):
            badge = '<span class="badge badge-success">' + at + '</span>'
        elif at == "RETURN":
            badge = '<span class="badge badge-warning">' + at + '</span>'
        else:
            badge = '<span class="badge badge-info">' + at + '</span>'
        rows += "<tr><td>" + str(h.get("item_name","")) + "</td>"
        rows += "<td>" + badge + "</td>"
        rows += '<td class="number-highlight">' + str(h.get("quantity_change",0)) + "</td>"
        rows += "<td>" + str(h.get("old_quantity",0)) + " → " + str(h.get("new_quantity",0)) + "</td>"
        rows += "<td>" + str(h.get("reference","")) + "</td>"
        rows += "<td>" + str(h.get("created_at",""))[:16] + "</td></tr>"

    if not rows:
        rows = '<tr><td colspan="6"><div class="empty-state"><div class="icon">📋</div><h3>No History</h3></div></td></tr>'

    body = """
    <div class="page-header"><h1>📋 Stock History</h1><span class="breadcrumb">Reports / Stock History</span></div>
    <div class="search-container"><span class="search-icon">🔍</span><input type="text" id="stockHistSearch" placeholder="Search..."></div>
    <div class="card"><h2>📋 All Stock Changes</h2><div style="overflow-x:auto;">
        <table id="stockHistTable"><thead><tr><th>Item</th><th>Action</th><th>Change</th><th>Old → New</th><th>Reference</th><th>Date</th></tr></thead>
        <tbody>""" + rows + """</tbody></table></div>
    </div>"""
    return render_page("Stock History", body, active="stock-history")


# =====================================================
# LOW STOCK / OUT OF STOCK / PROFIT / TOP ITEMS / TOP CUSTOMERS
# (Same as before but included for completeness)
# =====================================================

@app.route("/low-stock")
def low_stock_page():
    threshold = int(request.query.get("threshold", config.LOW_STOCK_THRESHOLD))
    try: low_items = inventory.get_low_stock_items(threshold)
    except: low_items = []

    rows = ""
    for i in low_items:
        rows += "<tr><td><strong>" + str(i["name"]) + "</strong></td>"
        rows += '<td><span class="badge badge-info">' + str(i.get("category","")) + "</span></td>"
        rows += "<td>" + stock_badge(i["stock_quantity"]) + "</td>"
        rows += '<td><a href="/addqty/' + str(i["id"]) + '" class="btn btn-success btn-sm">📦 Restock</a></td></tr>'

    if not rows:
        rows = '<tr><td colspan="4"><div class="empty-state"><div class="icon">✅</div><h3>All Good!</h3></div></td></tr>'

    body = """
    <div class="page-header"><h1>⚠️ Low Stock (""" + str(len(low_items)) + """)</h1></div>
    <div class="alert alert-warning">⚠️ """ + str(len(low_items)) + """ items ≤ """ + str(threshold) + """ units</div>
    <div class="card"><table><thead><tr><th>Item</th><th>Category</th><th>Stock</th><th>Action</th></tr></thead>
    <tbody>""" + rows + """</tbody></table></div>"""
    return render_page("Low Stock", body, active="low-stock")


@app.route("/out-of-stock")
def out_of_stock_page():
    try: oos = inventory.get_out_of_stock_items()
    except: oos = []
    rows = ""
    for i in oos:
        rows += "<tr><td><strong>" + str(i["name"]) + "</strong></td>"
        rows += '<td><span class="badge badge-info">' + str(i.get("category","")) + "</span></td>"
        rows += '<td><span class="badge badge-danger">OUT</span></td>'
        rows += '<td><a href="/addqty/' + str(i["id"]) + '" class="btn btn-success btn-sm">📦 Restock</a></td></tr>'
    if not rows:
        rows = '<tr><td colspan="4"><div class="empty-state"><div class="icon">✅</div><h3>All in stock!</h3></div></td></tr>'
    body = '<div class="page-header"><h1>🚫 Out of Stock (' + str(len(oos)) + ')</h1></div>'
    body += '<div class="card"><table><thead><tr><th>Item</th><th>Category</th><th>Status</th><th>Action</th></tr></thead><tbody>' + rows + '</tbody></table></div>'
    return render_page("Out of Stock", body, active="out-of-stock")


@app.route("/profit")
def profit_page():
    try: pd = sales.get_profit_analysis()
    except: pd = {"total_gain":0,"total_loss":0,"net_profit":0,"avg_profit_per_sale":0,"total_transactions":0}
    try: inv = inventory.total_inventory_worth()
    except: inv = {"total_purchase":0,"total_sale":0,"expected_profit":0}
    try: te = expenses.total_expenses()
    except: te = 0
    try: sm = sales.get_sales_summary()
    except: sm = {"total_sales":0,"total_qty":0}
    try: ls = loans.get_loan_summary()
    except: ls = {"total_remaining":0}
    net = float(pd["net_profit"]) - float(te)

    body = """
    <div class="page-header"><h1>📈 Profit Analysis</h1></div>
    <div class="stats-grid">
        <div class="stat-card green"><div class="stat-value">""" + fmt_money(sm["total_sales"]) + """</div><div class="stat-label">Revenue</div></div>
        <div class="stat-card purple"><div class="stat-value">""" + fmt_money(pd["total_gain"]) + """</div><div class="stat-label">Gross Profit</div></div>
        <div class="stat-card blue"><div class="stat-value">""" + fmt_money(pd["net_profit"]) + """</div><div class="stat-label">Net Profit</div></div>
        <div class="stat-card red"><div class="stat-value">""" + fmt_money(te) + """</div><div class="stat-label">Expenses</div></div>
    </div>
    <div class="grid-2">
        <div class="card"><h2>📊 Breakdown</h2><table>
            <tr><td>Revenue</td><td class="number-highlight">""" + fmt_money(sm["total_sales"]) + """</td></tr>
            <tr><td>Gross Profit</td><td>""" + profit_color(pd["total_gain"]) + """</td></tr>
            <tr><td>Net Sales Profit</td><td>""" + profit_color(pd["net_profit"]) + """</td></tr>
            <tr><td>Expenses</td><td class="profit-negative">""" + fmt_money(te) + """</td></tr>
            <tr><td><strong>Net After Expenses</strong></td><td><strong>""" + profit_color(net) + """</strong></td></tr>
        </table></div>
        <div class="card"><h2>💎 Assets</h2><table>
            <tr><td>Inventory Purchase Value</td><td class="number-highlight">""" + fmt_money(inv["total_purchase"]) + """</td></tr>
            <tr><td>Inventory Sale Value</td><td class="number-highlight">""" + fmt_money(inv["total_sale"]) + """</td></tr>
            <tr><td>Expected Stock Profit</td><td>""" + profit_color(inv["expected_profit"]) + """</td></tr>
            <tr><td>Loan Outstanding</td><td class="profit-negative">""" + fmt_money(ls["total_remaining"]) + """</td></tr>
            <tr><td>Transactions</td><td class="number-highlight">""" + str(pd["total_transactions"]) + """</td></tr>
        </table></div>
    </div>"""
    return render_page("Profit", body, active="profit")


@app.route("/top-items")
def top_items_page():
    try: ti = sales.get_top_selling_items(20)
    except: ti = []
    rows = ""
    for rank, t in enumerate(ti, 1):
        medal = ["🥇","🥈","🥉"][rank-1] if rank <= 3 else "#" + str(rank)
        rows += '<tr><td style="font-size:18px;">' + medal + "</td>"
        rows += "<td><strong>" + str(t["item_name"]) + "</strong></td>"
        rows += '<td class="number-highlight">' + str(t["total_sold"]) + "</td>"
        rows += '<td class="number-highlight">' + fmt_money(t["total_revenue"]) + "</td>"
        rows += "<td>" + profit_color(t["total_profit"]) + "</td></tr>"
    if not rows: rows = '<tr><td colspan="5"><div class="empty-state"><div class="icon">🏆</div><h3>No Data</h3></div></td></tr>'
    body = '<div class="page-header"><h1>🏆 Top Items</h1></div><div class="card"><table><thead><tr><th>Rank</th><th>Item</th><th>Sold</th><th>Revenue</th><th>Profit</th></tr></thead><tbody>' + rows + '</tbody></table></div>'
    return render_page("Top Items", body, active="top-items")


@app.route("/top-customers")
def top_customers_page():
    try: tc = sales.get_top_customers(20)
    except: tc = []
    rows = ""
    for rank, c in enumerate(tc, 1):
        medal = ["🥇","🥈","🥉"][rank-1] if rank <= 3 else "#" + str(rank)
        rows += '<tr><td style="font-size:18px;">' + medal + "</td>"
        rows += "<td><strong>" + str(c["customer_name"]) + "</strong></td>"
        rows += "<td>" + str(c.get("customer_phone","") or "-") + "</td>"
        rows += '<td class="number-highlight">' + str(c["total_orders"]) + "</td>"
        rows += '<td class="number-highlight">' + fmt_money(c["total_spent"]) + "</td></tr>"
    if not rows: rows = '<tr><td colspan="5"><div class="empty-state"><div class="icon">👑</div><h3>No Data</h3></div></td></tr>'
    body = '<div class="page-header"><h1>👑 Top Customers</h1></div><div class="card"><table><thead><tr><th>Rank</th><th>Customer</th><th>Phone</th><th>Orders</th><th>Spent</th></tr></thead><tbody>' + rows + '</tbody></table></div>'
    return render_page("Top Customers", body, active="top-customers")


# =====================================================
# VENDORS PAGE
# =====================================================

@app.route("/vendors")
def vendor_page():
    v = vendors.get_all_vendors()
    try: inv_vendors = inventory.vendor_summary()
    except: inv_vendors = []

    rows = ""
    for i in v:
        vn = safe_str(i.get("name",""))
        rows += "<tr><td><strong>" + str(i.get("name","")) + "</strong></td>"
        rows += "<td>" + str(i.get("contact","")) + "</td>"
        rows += "<td>" + str(i.get("created_at",""))[:10] + "</td>"
        rows += '<td><a href="javascript:void(0)" onclick="confirmDelete(\'/delete-vendor/' + str(i["id"]) + '\',\'' + vn + '\')" class="action-link danger">🗑️</a></td></tr>'
    if not rows: rows = '<tr><td colspan="4"><div class="empty-state"><div class="icon">🏭</div><h3>No Vendors</h3></div></td></tr>'

    vs_html = ""
    for vs in inv_vendors:
        vs_html += "<tr><td>" + str(vs["vendor"]) + "</td>"
        vs_html += '<td class="number-highlight">' + str(vs["item_count"]) + "</td>"
        vs_html += '<td class="number-highlight">' + fmt_money(vs["total_purchase"]) + "</td>"
        vs_html += '<td><a href="/inventory?vendor=' + str(vs["vendor"]) + '" class="action-link">View →</a></td></tr>'

    body = """
    <div class="page-header"><h1>🏭 Vendors (""" + str(len(v)) + """)</h1></div>
    <div class="grid-2">
        <div class="card"><h2>➕ Add Vendor</h2><form method="post">
            <div class="form-group"><label>Name</label><input name="name" required></div>
            <div class="form-group"><label>Contact</label><input name="contact"></div>
            <button class="btn btn-primary">➕ Add</button></form></div>
        <div class="card"><h2>📊 Vendor Inventory</h2><table><thead><tr><th>Vendor</th><th>Items</th><th>Value</th><th>View</th></tr></thead>
            <tbody>""" + (vs_html if vs_html else '<tr><td colspan="4" style="text-align:center;color:var(--text-secondary);">No data</td></tr>') + """</tbody></table></div>
    </div>
    <div class="card"><h2>📋 All Vendors</h2><div class="search-container"><span class="search-icon">🔍</span><input type="text" id="vendorSearch" placeholder="Search..."></div>
        <table id="vendorTable"><thead><tr><th>Name</th><th>Contact</th><th>Added</th><th>Action</th></tr></thead><tbody>""" + rows + """</tbody></table></div>"""
    return render_page("Vendors", body, active="vendors")

@app.post("/vendors")
def add_vendor_route():
    vendors.add_vendor(request.forms.get("name"), request.forms.get("contact"))
    try: logger.log_action("ADD_VENDOR", "Added: " + str(request.forms.get("name")))
    except: pass
    redirect("/vendors")

@app.route("/delete-vendor/<id:int>")
def delete_vendor_route(id):
    vendors.delete_vendor(id); redirect("/vendors")


# =====================================================
# CUSTOMERS PAGE
# =====================================================

@app.route("/customers")
def customer_page():
    c = customers.get_all_customers()
    rows = ""
    for i in c:
        cn = safe_str(i.get("name",""))
        rows += "<tr><td><strong>" + str(i.get("name","")) + "</strong></td>"
        rows += "<td>" + str(i.get("contact","")) + "</td>"
        rows += '<td class="number-highlight">' + fmt_money(i.get("total_spent",0)) + "</td>"
        rows += "<td>" + str(i.get("created_at",""))[:10] + "</td>"
        rows += '<td><a href="javascript:void(0)" onclick="confirmDelete(\'/delete-customer/' + str(i["id"]) + '\',\'' + cn + '\')" class="action-link danger">🗑️</a></td></tr>'
    if not rows: rows = '<tr><td colspan="5"><div class="empty-state"><div class="icon">👥</div><h3>No Customers</h3></div></td></tr>'

    body = """
    <div class="page-header"><h1>👥 Customers (""" + str(len(c)) + """)</h1></div>
    <div class="card" style="max-width:500px;margin-bottom:24px;"><h2>➕ Add Customer</h2><form method="post">
        <div class="form-group"><label>Name</label><input name="name" required></div>
        <div class="form-group"><label>Contact</label><input name="contact"></div>
        <button class="btn btn-primary">➕ Add</button></form></div>
    <div class="card"><h2>📋 All Customers</h2><div class="search-container"><span class="search-icon">🔍</span><input type="text" id="customerSearch" placeholder="Search..."></div>
        <table id="customerTable"><thead><tr><th>Name</th><th>Contact</th><th>Spent</th><th>Added</th><th>Action</th></tr></thead><tbody>""" + rows + """</tbody></table></div>"""
    return render_page("Customers", body, active="customers")

@app.post("/customers")
def add_customer_route():
    customers.add_customer(request.forms.get("name"), request.forms.get("contact"))
    try: logger.log_action("ADD_CUSTOMER", "Added: " + str(request.forms.get("name")))
    except: pass
    redirect("/customers")

@app.route("/delete-customer/<id:int>")
def delete_customer_route(id):
    customers.delete_customer(id); redirect("/customers")


# =====================================================
# EXPENSES PAGE
# =====================================================

@app.route("/expenses")
def expenses_page():
    all_exp = expenses.get_all_expenses()
    try: total_exp = expenses.total_expenses()
    except: total_exp = 0
    try: today_exp = expenses.today_total_expenses()
    except: today_exp = 0
    try: cat_exp = expenses.expenses_by_category()
    except: cat_exp = []

    rows = ""
    for e in all_exp:
        rows += "<tr><td><span class='badge badge-warning'>" + str(e.get("category","General")) + "</span></td>"
        rows += "<td>" + str(e.get("description","-")) + "</td>"
        rows += '<td class="number-highlight profit-negative">' + fmt_money(e.get("amount",0)) + "</td>"
        rows += "<td>" + payment_badge(e.get("payment_method","CASH")) + "</td>"
        rows += "<td>" + str(e.get("timestamp",""))[:16] + "</td>"
        rows += '<td><a href="javascript:void(0)" onclick="confirmDelete(\'/delete-expense/' + str(e["id"]) + '\',\'Expense\')" class="action-link danger">🗑️</a></td></tr>'
    if not rows: rows = '<tr><td colspan="6"><div class="empty-state"><div class="icon">💸</div><h3>No Expenses</h3></div></td></tr>'

    cat_html = ""
    for ce in cat_exp:
        cat_html += "<tr><td><span class='badge badge-warning'>" + str(ce["category"]) + "</span></td>"
        cat_html += '<td class="number-highlight">' + str(ce["count"]) + "</td>"
        cat_html += '<td class="number-highlight profit-negative">' + fmt_money(ce["total"]) + "</td></tr>"

    body = """
    <div class="page-header"><h1>💸 Expenses</h1></div>
    <div class="stats-grid">
        <div class="stat-card red"><div class="stat-value">""" + fmt_money(total_exp) + """</div><div class="stat-label">Total Expenses</div></div>
        <div class="stat-card yellow"><div class="stat-value">""" + fmt_money(today_exp) + """</div><div class="stat-label">Today Expenses</div></div>
        <div class="stat-card blue"><div class="stat-value">""" + str(len(all_exp)) + """</div><div class="stat-label">Records</div></div>
    </div>
    <div class="grid-2">
        <div class="card"><h2>➕ Add Expense</h2><form method="post">
            <div class="form-group"><label>Category</label><input name="category" placeholder="e.g. Rent, Salary" required></div>
            <div class="form-group"><label>Description</label><input name="description"></div>
            <div class="form-row">
                <div class="form-group"><label>Amount</label><input name="amount" type="number" step="0.01" min="0" required></div>
                <div class="form-group"><label>Payment</label><select name="payment_method"><option value="CASH">Cash</option><option value="ONLINE">Online</option><option value="CHEQUE">Cheque</option></select></div>
            </div>
            <button class="btn btn-danger">💸 Add</button></form></div>
        <div class="card"><h2>📊 By Category</h2><table><thead><tr><th>Category</th><th>Count</th><th>Total</th></tr></thead>
            <tbody>""" + (cat_html if cat_html else '<tr><td colspan="3" style="text-align:center;color:var(--text-secondary);">No data</td></tr>') + """</tbody></table></div>
    </div>
    <div class="card"><h2>📋 All Expenses</h2><div class="search-container"><span class="search-icon">🔍</span><input type="text" id="expenseSearch" placeholder="Search..."></div>
        <table id="expenseTable"><thead><tr><th>Category</th><th>Description</th><th>Amount</th><th>Payment</th><th>Date</th><th>Action</th></tr></thead><tbody>""" + rows + """</tbody></table></div>"""
    return render_page("Expenses", body, active="expenses")

@app.post("/expenses")
def add_expense_route():
    expenses.add_expense(request.forms.get("category"), request.forms.get("description"),
                         request.forms.get("amount"), request.forms.get("payment_method","CASH"))
    redirect("/expenses")

@app.route("/delete-expense/<id:int>")
def delete_expense_route(id):
    expenses.delete_expense(id); redirect("/expenses")


# =====================================================
# IMPORT / EXPORT / BACKUP / LOGS
# =====================================================

@app.route("/import")
def import_page():
    body = """
    <div class="page-header"><h1>📥 Import Data</h1></div>
    <div class="card" style="max-width:600px;">
        <h2>📥 Import Inventory</h2>
        <p style="color:var(--text-secondary);margin-bottom:20px;">Supported: CSV, XLS, XLSX</p>
        <form method="post" enctype="multipart/form-data">
            <div class="form-group"><label>Select File</label><input type="file" name="file" accept=".csv,.xls,.xlsx" required style="padding:15px;"></div>
            <button type="submit" class="btn btn-primary" style="font-size:16px;padding:12px 30px;">📥 Upload & Import</button>
        </form>
    </div>"""
    return render_page("Import", body, active="import")

@app.post("/import")
def do_import():
    file = request.files.get("file")
    if file:
        ext = file.filename.split(".")[-1] if "." in file.filename else "csv"
        full_path = "temp_import." + ext
        file.save(full_path, overwrite=True)
        result_msg = import_export.import_inventory_csv(full_path)
        try: logger.log_action("IMPORT", str(result_msg))
        except: pass
        body = '<div class="page-header"><h1>📥 Import Result</h1></div>'
        body += '<div class="alert alert-success">✅ ' + str(result_msg) + '</div>'
        body += '<a href="/inventory" class="btn btn-primary">📦 View Inventory</a>'
        return render_page("Import Result", body, active="import")
    body = '<div class="page-header"><h1>📥 Error</h1></div><div class="alert alert-danger">No file selected</div><a href="/import" class="btn btn-primary">← Back</a>'
    return render_page("Import Error", body, active="import")


@app.route("/export")
def export_page():
    export_type = request.query.get("type","")
    result = ""
    if export_type == "inventory":
        try: result = import_export.export_inventory_csv("export_inventory.csv")
        except Exception as e: result = "Error: " + str(e)
    elif export_type == "sales":
        try: result = import_export.export_sales_csv("export_sales.csv")
        except Exception as e: result = "Error: " + str(e)
    elif export_type == "loans":
        try: result = import_export.export_loans_csv("export_loans.csv")
        except Exception as e: result = "Error: " + str(e)

    alert_html = '<div class="alert alert-success">✅ ' + str(result) + '</div>' if result else ""

    body = """
    <div class="page-header"><h1>📤 Export Data</h1></div>""" + alert_html + """
    <div class="grid-3">
        <div class="card"><h2>📦 Inventory</h2><a href="/export?type=inventory" class="btn btn-primary">📦 Export CSV</a></div>
        <div class="card"><h2>💰 Sales</h2><a href="/export?type=sales" class="btn btn-success">💰 Export CSV</a></div>
        <div class="card"><h2>🏦 Loans</h2><a href="/export?type=loans" class="btn btn-warning">🏦 Export CSV</a></div>
    </div>"""
    return render_page("Export", body, active="export")


@app.route("/backup")
def backup_page():
    try: backups = backup_manager.list_backups()
    except: backups = []
    b_rows = ""
    for b in backups:
        b_rows += "<tr><td>💾 " + str(b["name"]) + "</td><td>" + str(b["size"]) + "</td></tr>"
    if not b_rows: b_rows = '<tr><td colspan="2"><div class="empty-state"><div class="icon">💾</div><h3>No Backups</h3></div></td></tr>'

    body = """
    <div class="page-header"><h1>💾 Backup Manager</h1></div>
    <div class="card" style="max-width:500px;margin-bottom:24px;">
        <h2>💾 Create Backup</h2>
        <p style="color:var(--text-secondary);margin-bottom:16px;">Auto-backup runs every hour. Manual backup below.</p>
        <a href="/create-backup" class="btn btn-primary" style="font-size:16px;padding:12px 30px;">💾 Create Backup Now</a>
    </div>
    <div class="card"><h2>📋 Backups (""" + str(len(backups)) + """)</h2>
        <table><thead><tr><th>File</th><th>Size</th></tr></thead><tbody>""" + b_rows + """</tbody></table></div>"""
    return render_page("Backup", body, active="backup")

@app.route("/create-backup")
def create_backup_route():
    path = backup_manager.create_backup()
    try: logger.log_action("BACKUP", "Created: " + str(path))
    except: pass
    body = '<div class="page-header"><h1>💾 Backup Created</h1></div>'
    body += '<div class="alert alert-success">✅ Saved to: ' + str(path) + '</div>'
    body += '<a href="/backup" class="btn btn-primary">← Back</a>'
    return render_page("Backup Created", body, active="backup")


@app.route("/logs")
def logs_page():
    try: log_list = logger.get_logs(200)
    except: log_list = []
    rows = ""
    for log in log_list:
        action = str(log.get("action",""))
        bc = "badge-success"
        if "DELETE" in action or "REVERSE" in action: bc = "badge-danger"
        elif "EDIT" in action or "UPDATE" in action: bc = "badge-warning"
        elif "SELL" in action: bc = "badge-info"
        elif "LOAN" in action: bc = "badge-purple"
        rows += '<tr><td><span class="badge ' + bc + '">' + action + '</span></td>'
        rows += '<td>' + str(log.get("details","-")) + '</td>'
        rows += '<td>' + str(log.get("timestamp",""))[:16] + '</td></tr>'
    if not rows: rows = '<tr><td colspan="3"><div class="empty-state"><div class="icon">📋</div><h3>No Logs</h3></div></td></tr>'

    body = """
    <div class="page-header">
        <div><h1>📋 Activity Logs</h1><span class="breadcrumb">System / Logs (""" + str(len(log_list)) + """)</span></div>
        <div><a href="/clear-logs" class="btn btn-danger btn-sm" onclick="return confirm('Clear all logs?')">🗑️ Clear</a></div>
    </div>
    <div class="search-container"><span class="search-icon">🔍</span><input type="text" id="logSearch" placeholder="Search logs..."></div>
    <div class="card"><table id="logTable"><thead><tr><th>Action</th><th>Details</th><th>Time</th></tr></thead>
        <tbody>""" + rows + """</tbody></table></div>"""
    return render_page("Logs", body, active="logs")

@app.route("/clear-logs")
def clear_logs_route():
    try: logger.clear_logs()
    except: pass
    redirect("/logs")


# =====================================================
# API ENDPOINTS
# =====================================================

@app.route("/api/inventory")
def api_inventory():
    response.content_type = "application/json"
    return json.dumps(inventory.get_all_items())

@app.route("/api/sales")
def api_sales():
    response.content_type = "application/json"
    return json.dumps(sales.get_all_sales())

@app.route("/api/search/<keyword>")
def api_search(keyword):
    response.content_type = "application/json"
    return json.dumps(inventory.search_items(keyword))

@app.route("/api/loans")
def api_loans():
    response.content_type = "application/json"
    return json.dumps(loans.get_all_loans())


# =====================================================
# START SERVER
# =====================================================

def start_server():
    db_manager.initialize_db()
    # Start auto backup
    try:
        backup_manager.start_auto_backup()
    except Exception:
        pass
    print("=" * 50)
    print("  KHAN ERP PRO v" + str(config.VERSION))
    print("  Created by " + config.CREATED_BY)
    print("  http://" + config.HOST + ":" + str(config.PORT))
    print("=" * 50)
    run(app, host=config.HOST, port=config.PORT, debug=True, reloader=False)