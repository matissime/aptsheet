#!/usr/bin/env python3
"""
Check C2 Server Status
Shows if the server is running and recent log output

Usage:
    python3 status_server.py
"""
import sys
import os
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


def get_process_info(pid):
    """Get process information"""
    try:
        import psutil
        proc = psutil.Process(pid)
        return {
            'status': proc.status(),
            'cpu_percent': proc.cpu_percent(interval=0.1),
            'memory_mb': proc.memory_info().rss / (1024 * 1024),
            'create_time': proc.create_time(),
            'cmdline': ' '.join(proc.cmdline())
        }
    except ImportError:
        return None
    except Exception:
        return None


def show_status():
    """Show server status"""
    print("=" * 60)
    print("AptSheet C2 Server Status")
    print("=" * 60)
    print()

    # Check if PID file exists
    if not PID_FILE.exists():
        print("❌ Server is NOT running")
        print()
        print("Start with: python3 start_server.py")
        return 1

    # Read PID
    try:
        with open(PID_FILE, 'r') as f:
            pid = int(f.read().strip())
    except (ValueError, IOError) as e:
        print(f"❌ Error reading PID file: {e}")
        return 1

    # Check if process is alive
    if not is_process_alive(pid):
        print("⚠️  Server PID file exists but process is NOT running")
        print(f"   PID: {pid} (dead)")
        print()
        print("Clean up with: python3 kill_server.py")
        return 1

    # Server is running
    print("✅ Server is RUNNING")
    print()
    print(f"📊 Process Information:")
    print(f"   PID: {pid}")

    # Get detailed process info if psutil is available
    proc_info = get_process_info(pid)
    if proc_info:
        from datetime import datetime
        start_time = datetime.fromtimestamp(proc_info['create_time'])
        uptime = datetime.now() - start_time

        print(f"   Status: {proc_info['status']}")
        print(f"   CPU: {proc_info['cpu_percent']:.1f}%")
        print(f"   Memory: {proc_info['memory_mb']:.1f} MB")
        print(f"   Started: {start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"   Uptime: {uptime}")
        print(f"   Command: {proc_info['cmdline'][:80]}...")

    print()
    print(f"📁 Files:")
    print(f"   PID file: {PID_FILE}")
    print(f"   Log file: {LOG_FILE}")

    # Show recent log entries
    if LOG_FILE.exists():
        print()
        print("📋 Recent Log Output (last 15 lines):")
        print("-" * 60)
        try:
            with open(LOG_FILE, 'r') as f:
                lines = f.readlines()
                for line in lines[-15:]:
                    print(f"  {line.rstrip()}")
        except Exception as e:
            print(f"  Error reading log: {e}")
        print("-" * 60)

    print()
    print("📋 Commands:")
    print(f"   - View live logs: tail -f {LOG_FILE}")
    print(f"   - Use CLI: python3 server/cli.py list")
    print(f"   - Stop server: python3 kill_server.py")
    print()

    return 0


if __name__ == '__main__':
    sys.exit(show_status())
