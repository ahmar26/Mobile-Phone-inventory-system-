# ==========================================
# KHAN ERP PRO - DESKTOP LAUNCHER v5.0
# Created by MR AHMED
# ==========================================

import threading
import time
import sys
import config


def start_server():
    try:
        import web_ui
        web_ui.start_server()
    except Exception as e:
        print("Server Error: " + str(e))


def main():
    print("=" * 50)
    print("  " + config.APP_NAME + " v" + config.VERSION)
    print("  Created by " + config.CREATED_BY)
    print("  Starting server...")
    print("=" * 50)

    server_thread = threading.Thread(target=start_server, daemon=True)
    server_thread.start()
    time.sleep(2)

    try:
        import webview
        webview.create_window(
            "💎 " + config.APP_NAME + " v" + config.VERSION + " - by " + config.CREATED_BY,
            "http://" + config.HOST + ":" + str(config.PORT),
            width=1400, height=900,
            resizable=True, min_size=(800, 600)
        )
        webview.start()
    except ImportError:
        print("  Webview not installed. Using browser mode.")
        print("  Open: http://" + config.HOST + ":" + str(config.PORT))
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n  Shutting down...")
            sys.exit(0)
    except Exception as e:
        print("  Webview Error: " + str(e))
        print("  Open: http://" + config.HOST + ":" + str(config.PORT))
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            sys.exit(0)


if __name__ == "__main__":
    main()