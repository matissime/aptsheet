#!/usr/bin/env python3
"""
Stop C2 Server
Gracefully stops the background C2 server daemon

Usage:
    python3 kill_server.py
"""
import sys
import os
import signal
import time
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

PID_FILE = project_root / '.server.pid'
LOG_FILE = project_root / 'server.log'


def is_process_alive(pid):
    """Check if process with given PID is alive"""
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False


def kill_server():
    """Stop the server daemon"""
    print("=" * 60)
    print("Stopping AptSheet C2 Server")
    print("=" * 60)
    print()

    # Check if PID file exists
    if not PID_FILE.exists():
        print("❌ Server is not running (no PID file found)")
        print(f"   PID file: {PID_FILE}")
        return 1

    # Read PID
    try:
        with open(PID_FILE, 'r') as f:
            pid = int(f.read().strip())
    except (ValueError, IOError) as e:
        print(f"❌ Error reading PID file: {e}")
        PID_FILE.unlink()
        return 1

    print(f"[*] Found server process: PID {pid}")

    # Check if process is actually running
    if not is_process_alive(pid):
        print("⚠️  Process is not running (stale PID file)")
        PID_FILE.unlink()
        print("[+] Cleaned up PID file")
        return 0

    # Try graceful shutdown first (SIGTERM)
    print("[*] Sending SIGTERM (graceful shutdown)...")
    try:
        os.kill(pid, signal.SIGTERM)
    except ProcessLookupError:
        print("⚠️  Process already terminated")
        PID_FILE.unlink()
        return 0
    except PermissionError:
        print("❌ Permission denied - are you the owner of this process?")
        return 1

    # Wait for process to terminate
    print("[*] Waiting for server to stop...")
    for i in range(10):
        time.sleep(0.5)
        if not is_process_alive(pid):
            print(f"[+] Server stopped gracefully")
            PID_FILE.unlink()
            print(f"[+] Cleaned up PID file")
            print()
            print("✅ Server stopped successfully")
            print()
            print(f"   Log file saved: {LOG_FILE}")
            print()
            return 0

    # If still running, try force kill (SIGKILL)
    print("[!] Server didn't stop gracefully, forcing...")
    try:
        os.kill(pid, signal.SIGKILL)
        time.sleep(1)
    except ProcessLookupError:
        pass

    if not is_process_alive(pid):
        print(f"[+] Server killed (forced)")
        PID_FILE.unlink()
        print(f"[+] Cleaned up PID file")
        print()
        print("✅ Server stopped (forced)")
        print()
        return 0
    else:
        print("❌ Failed to kill server process!")
        print(f"   Try manually: kill -9 {pid}")
        return 1


if __name__ == '__main__':
    sys.exit(kill_server())
