# ==========================================
# KHAN ERP PRO - BACKUP MANAGER v5.0
# Auto + Manual Backup
# Created by MR AHMED
# ==========================================

import shutil
import config
import os
from datetime import datetime
import threading
import time


def create_backup():
    try:
        if not os.path.exists(config.DATABASE_NAME):
            return "Database not found."
        backup_folder = "backups"
        if not os.path.exists(backup_folder):
            os.makedirs(backup_folder)
        backup_name = "backup_" + datetime.now().strftime('%Y%m%d_%H%M%S') + ".db"
        backup_path = os.path.join(backup_folder, backup_name)
        shutil.copy2(config.DATABASE_NAME, backup_path)
        return os.path.abspath(backup_path)
    except Exception as e:
        return "Backup Failed: " + str(e)


def restore_backup(backup_path):
    try:
        if not os.path.exists(backup_path):
            return "Backup file not found."
        shutil.copy2(backup_path, config.DATABASE_NAME)
        return "Restore Successful"
    except Exception as e:
        return "Restore Failed: " + str(e)


def list_backups():
    backup_folder = "backups"
    if not os.path.exists(backup_folder):
        return []
    files = os.listdir(backup_folder)
    backups = []
    for f in sorted(files, reverse=True):
        if f.endswith(".db"):
            full_path = os.path.join(backup_folder, f)
            size = os.path.getsize(full_path)
            backups.append({
                "name": f,
                "path": full_path,
                "size": str(round(size / 1024, 1)) + " KB"
            })
    return backups


def delete_backup(backup_name):
    try:
        backup_folder = "backups"
        path = os.path.join(backup_folder, backup_name)
        if os.path.exists(path):
            os.remove(path)
            return True
    except Exception:
        pass
    return False


def auto_backup_loop():
    """Background auto backup every interval"""
    while True:
        try:
            time.sleep(config.AUTO_BACKUP_INTERVAL)
            if config.AUTO_BACKUP_ENABLED:
                create_backup()
                # Keep only last 20 backups
                cleanup_old_backups(20)
        except Exception:
            pass


def cleanup_old_backups(keep=20):
    try:
        backup_folder = "backups"
        if not os.path.exists(backup_folder):
            return
        files = sorted(os.listdir(backup_folder))
        db_files = [f for f in files if f.endswith(".db")]
        if len(db_files) > keep:
            for f in db_files[:-keep]:
                try:
                    os.remove(os.path.join(backup_folder, f))
                except Exception:
                    pass
    except Exception:
        pass


def start_auto_backup():
    """Start auto backup in background thread"""
    t = threading.Thread(target=auto_backup_loop, daemon=True)
    t.start()