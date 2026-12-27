"""
PhantomEye Master 1-Click Launcher
Starts FastAPI + WebSocket Backend, Serves GIS Tactical Frontend, and Runs AI Background Pipeline.
Supports both cleartext HTTP (default) and TLS / HTTPS encryption (--ssl).
"""

import uvicorn
import webbrowser
import threading
import time
import os
import sys
import argparse
from pathlib import Path

# Fix for FFmpeg libavcodec async_lock crash during multithreaded stream decoding
os.environ["OPENCV_FFMPEG_THREADS"] = "1"

# Configure UTF-8 for Windows console
if sys.platform == "win32":
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from backend.config import ENABLE_BACKGROUND_DAEMON


def open_browser(url: str):
    time.sleep(1.5)
    print(f"\n[+] Opening PhantomEye Tactical GIS Command Dashboard in Browser: {url}")
    try:
        webbrowser.open(url)
    except Exception:
        pass


def main():
    parser = argparse.ArgumentParser(description="PhantomEye Surveillance Command Platform Launcher")
    parser.add_argument("--ssl", action="store_true", help="Enable HTTPS/TLS encrypted mode with SSL certificates")
    parser.add_argument("--port", type=int, default=8000, help="Port to bind server (default: 8000)")
    parser.add_argument("--host", type=str, default="0.0.0.0", help="Host interface to bind (default: 0.0.0.0)")
    parser.add_argument("--no-browser", action="store_true", help="Do not automatically launch web browser")
    args = parser.parse_args()

    use_ssl = args.ssl or os.environ.get("ENABLE_SSL", "").lower() in ["true", "1", "yes"]

    ssl_keyfile = None
    ssl_certfile = None
    protocol = "http"

    if use_ssl:
        protocol = "https"
        certs_dir = BASE_DIR / "certs"
        cert_path = certs_dir / "cert.pem"
        key_path = certs_dir / "key.pem"

        if not (cert_path.exists() and key_path.exists()):
            try:
                from scripts.generate_ssl_certs import generate_self_signed_cert
                generate_self_signed_cert(certs_dir)
            except Exception as e:
                print(f"[!] Warning: Failed to generate SSL certificates ({e}). Falling back to HTTP.")
                use_ssl = False
                protocol = "http"

        if use_ssl:
            ssl_certfile = str(cert_path)
            ssl_keyfile = str(key_path)

    dashboard_url = f"{protocol}://localhost:{args.port}"

    print("=" * 75)
    print("  [*] RED EYE (PHANTOMEYE) - STATEWIDE CCTV AI COMMAND PLATFORM")
    print(f"  [+] Security Mode    : {'TLS / HTTPS Encrypted (X.509)' if use_ssl else 'HTTP Standard (Local Dev)'}")
    print(f"  [+] Dashboard URL    : {dashboard_url}")
    print("  [+] Model 1 Registry : 30 Active Sentinel Feeds (Scalable to 80,000 Statewide)")
    print("  [+] Model 3 Gateway  : ONVIF Profile T / Hikvision ISAPI & Smart City ICCC")
    print("  [+] Model 4 Central  : Multi-Role RBAC (Police Admin, Traffic Ops, RTO Inspector)")
    print("=" * 75)

    # Launch browser automatically if not suppressed
    if not args.no_browser:
        threading.Thread(target=open_browser, args=(dashboard_url,), daemon=True).start()

    # Start Background Ingestion Pipeline
    if ENABLE_BACKGROUND_DAEMON:
        try:
            from core_ai.background_ingester import ingester_daemon
            ingester_daemon.start()
        except Exception as e:
            print(f"[!] Failed to start background ingester: {e}")
    else:
        print("[*] Background Ingester Daemon is DISABLED (can be enabled in backend/config.py)")

    # Start FastAPI Uvicorn Server
    try:
        uvicorn_kwargs = {
            "app": "backend.app:app",
            "host": args.host,
            "port": args.port,
            "reload": False,
            "log_level": "info"
        }
        if use_ssl and ssl_certfile and ssl_keyfile:
            uvicorn_kwargs["ssl_certfile"] = ssl_certfile
            uvicorn_kwargs["ssl_keyfile"] = ssl_keyfile

        uvicorn.run(**uvicorn_kwargs)
    except KeyboardInterrupt:
        print("\n[*] Shutting down Red EYE server...")
    finally:
        if ENABLE_BACKGROUND_DAEMON:
            try:
                from core_ai.background_ingester import ingester_daemon
                ingester_daemon.stop()
            except Exception:
                pass
        print("[*] Shutdown complete. Goodbye.")


if __name__ == "__main__":
    main()
