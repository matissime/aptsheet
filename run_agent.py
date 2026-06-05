#!/usr/bin/env python3
"""
Agent Launcher Script
Properly sets up Python path and runs the agent

Usage:
    python3 run_agent.py [--daemon] [--once]
"""
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Now import and run agent
from agent.agent import main

if __name__ == '__main__':
    main()
