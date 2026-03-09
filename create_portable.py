# ==========================================
# FILE: create_portable.py
# Creates portable package with embedded Python
# Created by MR AHMED
# ==========================================

import os
import sys
import shutil
import urllib.request
import zipfile


def create_portable():
    print("=" * 50)
    print("  KHAN ERP PRO - Portable Creator")
    print("  Created by MR AHMED")
    print("=" * 50)

    output_folder = "KhanERP_Portable"

    # Clean old folder
    if os.path.exists(output_folder):
        shutil.rmtree(output_folder)

    os.makedirs(output_folder)

    # Copy all Python files
    py_files = [
        "config.py", "db_manager.py", "logger.py",
        "inventory.py", "sales.py", "vendors.py",
        "customers.py", "expenses.py", "loans.py",
        "backup_manager.py", "import_export.py",
        "crypto_utils.py", "web_ui.py", "desktop_app.py",
        "main.py"
    ]

    print("\nCopying files...")
    for f in py_files:
        if os.path.exists(f):
            shutil.copy2(f, output_folder)
            print("  Copied: " + f)

    # Create backups folder
    os.makedirs(os.path.join(output_folder, "backups"), exist_ok=True)

    # Create launcher batch file
    launcher = """@echo off
echo ==========================================
echo   KHAN ERP PRO v5.0
echo   Created by MR AHMED
echo ==========================================
echo.
echo Starting application...
echo DO NOT CLOSE THIS WINDOW!
echo.

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% equ 0 (
    echo [OK] Python found
    echo Installing dependencies...
    pip install bottle pandas openpyxl >nul 2>&1
    echo [OK] Dependencies ready
    echo.
    echo Starting KHAN ERP PRO...
    echo Open browser: http://127.0.0.1:8080
    echo.
    python desktop_app.py
) else (
    echo [ERROR] Python not found!
    echo.
    echo Please install Python from:
    echo https://www.python.org/downloads/
    echo.
    echo IMPORTANT: Check "Add Python to PATH"
    echo during installation!
    echo.
    pause
)
"""

    with open(os.path.join(output_folder, "START_KHAN_ERP.bat"), "w") as f:
        f.write(launcher)

    # Create installer batch
    installer = """@echo off
echo ==========================================
echo   KHAN ERP PRO - First Time Setup
echo   Created by MR AHMED
echo ==========================================
echo.

python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo Python not found! Installing...
    echo.
    echo Please download Python from:
    echo https://www.python.org/downloads/
    echo.
    echo IMPORTANT: Check "Add Python to PATH"!
    echo.
    echo After installing Python, run this again.
    pause
    exit
)

echo [OK] Python found!
echo.
echo Installing required packages...
echo.

pip install bottle
pip install pandas
pip install openpyxl

echo.
echo ==========================================
echo   Setup Complete!
echo   Double-click START_KHAN_ERP.bat to run
echo ==========================================
echo.
pause
"""

    with open(os.path.join(output_folder, "FIRST_TIME_SETUP.bat"), "w") as f:
        f.write(installer)

    # Create README
    readme = """
==========================================
  KHAN ERP PRO v5.0
  Created by MR AHMED
==========================================

HOW TO USE:
-----------

FIRST TIME (one time only):
1. Install Python from https://www.python.org/downloads/
   IMPORTANT: Check "Add Python to PATH" during install!
2. Double-click: FIRST_TIME_SETUP.bat
3. Wait for setup to complete

EVERY TIME:
1. Double-click: START_KHAN_ERP.bat
2. Browser will open automatically
3. DO NOT close the black command window

TO STOP:
- Close the command window

YOUR DATA:
- Database: khan_erp.db (in this folder)
- Backups: backups/ folder (auto-created)
- Keep this folder safe!

FEATURES:
- Inventory Management
- Sales (Cash/Credit/Online/Cheque)
- Loan/Credit System
- Daily/Weekly/Monthly Reports
- Expense Tracking
- Import/Export CSV/Excel
- Auto Backup
- And much more!

==========================================
  Created by MR AHMED
==========================================
"""

    with open(os.path.join(output_folder, "README.txt"), "w") as f:
        f.write(readme)

    print("\n" + "=" * 50)
    print("  PORTABLE PACKAGE CREATED!")
    print("  Folder: " + os.path.abspath(output_folder))
    print("=" * 50)
    print()
    print("  To use on another computer:")
    print("  1. Copy the '" + output_folder + "' folder")
    print("  2. Run FIRST_TIME_SETUP.bat (one time)")
    print("  3. Run START_KHAN_ERP.bat (every time)")
    print()


if __name__ == "__main__":
    create_portable()