# ==========================================
# FILE: desktop_app.py
# KHAN ERP PRO - Desktop Application
# Created by MR AHMED
# ==========================================

import threading
import time
import sys
import os
import webbrowser
import socket


# =========================================
# Ensure we find files when running as EXE
# =========================================
def get_base_path():
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


# Set working directory
os.chdir(get_base_path())

import config


def is_port_available(port):
    """Check if port is available"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(1)
        result = sock.connect_ex(('127.0.0.1', port))
        sock.close()
        return result != 0
    except Exception:
        return True


def find_free_port(start=8080):
    """Find a free port starting from start"""
    for port in range(start, start + 100):
        if is_port_available(port):
            return port
    return start


def start_server(port):
    """Start the web server"""
    try:
        config.PORT = port
        import web_ui
        web_ui.start_server()
    except Exception as e:
        print("Server Error: " + str(e))
        input("Press Enter to close...")


def open_browser(port):
    """Open browser after server starts"""
    url = "http://127.0.0.1:" + str(port)
    max_wait = 10
    waited = 0

    while waited < max_wait:
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            result = sock.connect_ex(('127.0.0.1', port))
            sock.close()
            if result == 0:
                webbrowser.open(url)
                return
        except Exception:
            pass
        time.sleep(0.5)
        waited += 0.5

    # Try anyway
    webbrowser.open(url)


def main():
    print("=" * 50)
    print("  KHAN ERP PRO v" + str(config.VERSION))
    print("  Created by " + config.CREATED_BY)
    print("=" * 50)
    print()

    # Find free port
    port = find_free_port(config.PORT)
    config.PORT = port

    print("  Starting on port " + str(port) + "...")
    print("  URL: http://127.0.0.1:" + str(port))
    print()
    print("  DO NOT CLOSE THIS WINDOW!")
    print("  Close this window to stop the app.")
    print("=" * 50)

    # Start server in background
    server_thread = threading.Thread(
        target=start_server,
        args=(port,),
        daemon=True
    )
    server_thread.start()

    # Open browser
    time.sleep(1.5)
    browser_thread = threading.Thread(
        target=open_browser,
        args=(port,),
        daemon=True
    )
    browser_thread.start()

    # Keep running
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n  Shutting down...")
        sys.exit(0)


if __name__ == "__main__":
    main()