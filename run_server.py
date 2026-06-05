#!/usr/bin/env python3
"""
C2 Server Launcher Script
Properly sets up Python path and runs the C2 server

Usage:
    python3 run_server.py
"""
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Now import and run server
from server.server import main

if __name__ == '__main__':
    main()
