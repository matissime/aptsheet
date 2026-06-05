#!/usr/bin/env python3
"""
Start C2 Server in Background
Launches the C2 server as a daemon process

Usage:
    python3 start_server.py
"""
import sys
import os
import subprocess
import time
import signal
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

PID_FILE = project_root / '.server.pid'
LOG_FILE = project_root / 'server.log'


def is_server_running():
    """Check if server is already running"""
    if not PID_FILE.exists():
        return False

    try:
        with open(PID_FILE, 'r') as f:
            pid = int(f.read().strip())

        # Check if process is alive
        os.kill(pid, 0)
        return True
    except (ProcessLookupError, ValueError):
        # PID file exists but process is dead
        PID_FILE.unlink()
        return False


def start_server():
    """Start server in background"""
    print("=" * 60)
    print("Starting AptSheet C2 Server in Background")
    print("=" * 60)
    print()

    # Check if already running
    if is_server_running():
        print("❌ Server is already running!")
        print(f"   PID file: {PID_FILE}")
        print(f"   Use 'python3 kill_server.py' to stop it first")
        return 1

    # Start server process
    print("[*] Starting server daemon...")
    print()

    # Open log file
    log_file = open(LOG_FILE, 'w')

    process = subprocess.Popen(
        [sys.executable, str(project_root / 'run_server.py')],
        stdout=log_file,
        stderr=log_file,
        cwd=str(project_root),
        start_new_session=True  # Detach from terminal
    )

    # Wait a moment for server to start
    time.sleep(2)

    # Check if process is still alive
    if process.poll() is not None:
        print("❌ Server failed to start!")
        print(f"[*] Check log file for errors: {LOG_FILE}")
        print()
        print("Last 20 lines of log:")
        print("-" * 60)
        try:
            log_file.close()
            with open(LOG_FILE, 'r') as f:
                lines = f.readlines()
                print(''.join(lines[-20:]))
        except:
            print("(Could not read log file)")
        print("-" * 60)
        return 1

    # Save PID
    with open(PID_FILE, 'w') as f:
        f.write(str(process.pid))

    print(f"[+] Server started in background (PID: {process.pid})")
    print(f"[*] Log file: {LOG_FILE}")
    print(f"[*] Watching live output for 8 seconds...")
    print()
    print("=" * 60)

    # Watch log file in real-time for startup
    log_file.close()  # Close for reading

    last_size = 0

    # Set stdin to non-blocking mode
    import select
    import tty
    import termios

    # Save terminal settings
    old_settings = None
    try:
        old_settings = termios.tcgetattr(sys.stdin)
        tty.setcbreak(sys.stdin.fileno())
    except:
        # If not a TTY (e.g., running in some environments), fall back to blocking input
        old_settings = None

    try:
        # Show live output until user presses 'E'
        while True:
            # Check for user input (non-blocking)
            if old_settings:
                # Non-blocking check
                if select.select([sys.stdin], [], [], 0)[0]:
                    key = sys.stdin.read(1).upper()
                    if key == 'E':
                        print("\n[*] Exiting live view (server continues running)")
                        break

            # Read and display new log content
            if LOG_FILE.exists():
                current_size = LOG_FILE.stat().st_size
                if current_size > last_size:
                    with open(LOG_FILE, 'r') as f:
                        f.seek(last_size)
                        new_content = f.read()
                        print(new_content, end='', flush=True)
                        last_size = current_size

            time.sleep(0.2)

    except KeyboardInterrupt:
        print("\n[*] Interrupted (server continues running)")
    finally:
        # Restore terminal settings
        if old_settings:
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, old_settings)

    print("=" * 60)
    print()

    # Check if still running
    if not is_server_running():
        print("❌ Server failed to start!")
        print("   Check the full log file for errors:")
        print(f"   cat {LOG_FILE}")
        return 1
    print("✅ Server is running!")
    print()
    print("📋 Next steps:")
    print(f"   - View logs: tail -f {LOG_FILE}")
    print(f"   - Use CLI: python3 server/cli.py list")
    print(f"   - Stop server: python3 kill_server.py")
    print()

    return 0


if __name__ == '__main__':
    sys.exit(start_server())
