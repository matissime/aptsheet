#!/bin/bash
# AptSheet Convenience Runner
# Updated: 2026-06-05

set -e

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Activate venv if it exists
if [ -d "venv" ]; then
    if [ -f "venv/bin/activate" ]; then
        # Linux/Mac
        source venv/bin/activate
    elif [ -f "venv/Scripts/activate" ]; then
        # Windows (Git Bash)
        source venv/Scripts/activate
    fi
fi

show_help() {
    cat << EOF
AptSheet C2 Framework - Quick Runner

Usage: ./run.sh [command]

Server Commands:
  start-server    Start C2 server in background daemon mode
  stop-server     Stop background C2 server
  server-status   Check server status and logs
  server          Start C2 server in foreground (interactive)

Agent Commands:
  agent           Start agent (auto-registers with C2)
  agent-once CMD  Run single agent command

CLI Commands:
  cli             Start interactive CLI (Metasploit-style)
  webui           Start web UI with built-in terminal (port 5000)
  list            List all registered agents
  show AGENT      Show agent details and tasks
  task AGENT CMD  Task an agent with command
  retrieve        Retrieve files from all agents
  files           List reconstructed files

Utility Commands:
  setup           Check setup and dependencies
  setup-wine      Install Windows Python in Wine (Linux → Windows cross-compile)
  diagnose        Run full diagnostic check
  build           Build agent executable (current platform)
  build-windows   Build Windows .exe via Wine (Linux server only)
  cleanup         Clean all sheets and runtime data (preserves credentials)
  help            Show this help message

Examples:
  ./run.sh start-server              # Start server daemon
  ./run.sh server-status             # Check server status
  ./run.sh agent                     # Start agent
  ./run.sh list                      # List agents
  ./run.sh task abc123 sysinfo       # Task agent
  ./run.sh retrieve                  # Get all files
  ./run.sh build                     # Build agent for current platform
  ./run.sh build-windows             # Build Windows .exe (requires Wine)

Documentation:
  See docs/QUICKSTART.md for getting started
  See docs/USAGE.md for detailed usage
  See docs/ for all documentation

EOF
}

check_setup() {
    echo "========================================"
    echo "AptSheet Setup Check"
    echo "========================================"
    echo

    # Check Python
    if command -v python3 &> /dev/null; then
        echo "✓ Python: $(python3 --version)"
    else
        echo "✗ Python 3 not found"
        exit 1
    fi

    # Check venv
    echo
    echo "Checking virtual environment..."
    if [ -d "venv" ]; then
        echo "  ✓ Virtual environment found (venv/)"
        if [ -n "$VIRTUAL_ENV" ]; then
            echo "  ✓ Virtual environment is active"
        else
            echo "  ⚠️  Virtual environment exists but not active"
            echo "     Activate with: source venv/bin/activate"
            echo "     Or run commands via: ./run.sh [command]"
        fi
    else
        echo "  ⚠️  No virtual environment found"
        echo "     Create one with:"
        echo "       python3 -m venv venv"
        echo "       source venv/bin/activate"
        echo "       pip install -r requirements.txt"
    fi

    # Check dependencies
    echo
    echo "Checking dependencies..."

    deps=("gspread" "google-auth" "google-api-python-client")
    missing=()

    for dep in "${deps[@]}"; do
        if python3 -c "import ${dep//-/_}" 2>/dev/null; then
            echo "  ✓ $dep"
        else
            echo "  ✗ $dep"
            missing+=("$dep")
        fi
    done

    if [ ${#missing[@]} -gt 0 ]; then
        echo
        echo "⚠️  Missing dependencies: ${missing[*]}"
        if [ -d "venv" ]; then
            echo ""
            echo "Install into venv:"
            echo "  source venv/bin/activate"
            echo "  pip install -r requirements.txt"
        else
            echo ""
            echo "Setup venv and install:"
            echo "  python3 -m venv venv"
            echo "  source venv/bin/activate"
            echo "  pip install -r requirements.txt"
        fi
    fi

    # Check credentials
    echo
    echo "Checking credentials..."

    if [ -f "keys/agent_service_account.json" ]; then
        echo "  ✓ Agent credentials (keys/agent_service_account.json)"
    else
        echo "  ✗ Agent credentials missing"
        echo "     Expected: keys/agent_service_account.json"
    fi

    if [ -f "keys/c2_service_account.json" ]; then
        echo "  ✓ C2 credentials (keys/c2_service_account.json)"
    else
        echo "  ✗ C2 credentials missing"
        echo "     Expected: keys/c2_service_account.json"
    fi

    # Check master sheet config
    echo
    echo "Checking configuration..."

    if [ -f "keys/master_config.json" ]; then
        echo "  ✓ Master sheet configured (keys/master_config.json)"
    else
        echo "  ⚠️  Master sheet not configured yet"
        echo "     Will be auto-created on first server launch"
    fi

    echo
    echo "========================================"
    echo "Setup check complete"
    echo "========================================"
    echo
    if [ ${#missing[@]} -gt 0 ]; then
        echo "Next steps:"
        echo "  1. Setup venv (if not done):"
        echo "       python3 -m venv venv"
        echo "       source venv/bin/activate"
        echo "  2. Install dependencies:"
        echo "       pip install -r requirements.txt"
        echo "  3. Add credentials to keys/ folder"
        echo "  4. Setup OAuth:"
        echo "       python3 setup_oauth.py"
        echo "  5. Start server:"
        echo "       ./run.sh start-server"
        echo "  6. Check docs/QUICKSTART.md for details"
    else
        echo "✅ All dependencies installed!"
        echo
        echo "Next steps:"
        echo "  1. Add credentials to keys/ folder (if not done)"
        echo "  2. Setup OAuth: python3 setup_oauth.py"
        echo "  3. Start server: ./run.sh start-server"
        echo "  4. Check docs/QUICKSTART.md for details"
    fi
}

quick_deps_check() {
    # Quick check for critical dependencies (no output unless error)
    python3 -c "import gspread, google.auth" 2>/dev/null
    if [ $? -ne 0 ]; then
        echo ""
        echo "❌ ERROR: Required Python packages not installed"
        echo ""
        echo "Install dependencies:"
        echo "  pip install -r requirements.txt"
        echo ""
        echo "Or run setup check:"
        echo "  ./run.sh setup"
        echo ""
        exit 1
    fi
}

case "${1:-help}" in
    start-server)
        quick_deps_check
        echo "Starting C2 server in background..."
        python3 start_server.py
        ;;

    stop-server)
        echo "Stopping C2 server..."
        python3 kill_server.py
        ;;

    server-status)
        echo "Checking server status..."
        python3 status_server.py
        ;;

    server)
        quick_deps_check
        echo "Starting C2 server (foreground mode)..."
        python3 run_server.py
        ;;

    agent)
        quick_deps_check
        if [ -n "$2" ]; then
            shift
            echo "Starting agent with args: $@"
            python3 run_agent.py "$@"
        else
            echo "Starting agent..."
            python3 run_agent.py
        fi
        ;;

    agent-once)
        quick_deps_check
        if [ -z "$2" ]; then
            echo "Error: Command required"
            echo "Usage: ./run.sh agent-once COMMAND [ARGS]"
            exit 1
        fi
        shift
        echo "Running agent once: $@"
        python3 run_agent.py --once "$@"
        ;;

    cli)
        quick_deps_check
        python3 server/cli.py
        ;;

    webui)
        quick_deps_check
        echo "Starting Web UI on http://0.0.0.0:5000"
        python3 server/web_ui.py
        ;;

    list)
        quick_deps_check
        echo "Listing registered agents..."
        python3 server/cli.py list
        ;;

    show)
        quick_deps_check
        if [ -z "$2" ]; then
            echo "Error: Agent ID required"
            echo "Usage: ./run.sh show AGENT_ID"
            exit 1
        fi
        python3 server/cli.py show "$2"
        ;;

    task)
        quick_deps_check
        if [ -z "$2" ] || [ -z "$3" ]; then
            echo "Error: Agent ID and command required"
            echo "Usage: ./run.sh task AGENT_ID COMMAND [ARGS]"
            exit 1
        fi
        agent_id="$2"
        command="$3"
        shift 3
        args="$*"
        echo "Tasking agent $agent_id: $command $args"
        python3 server/cli.py task "$agent_id" "$command" "$args"
        ;;

    retrieve)
        quick_deps_check
        echo "Retrieving files from agents..."
        if [ -n "$2" ]; then
            python3 server/cli.py retrieve --agent "$2"
        else
            python3 server/cli.py retrieve
        fi
        ;;

    files)
        quick_deps_check
        echo "Listing reconstructed files..."
        python3 server/cli.py files
        ;;

    build)
        quick_deps_check
        shift
        echo "Building agent executable..."
        if [ $# -eq 0 ]; then
            python3 builder/build_cli.py build --help
        else
            python3 builder/build_cli.py build "$@"
        fi
        ;;

    build-windows)
        quick_deps_check
        shift
        echo "Building Windows .exe via Wine..."
        if [ $# -eq 0 ]; then
            echo "Usage: ./run.sh build-windows --master-sheet SHEET_ID [--name NAME] [--stealth]"
            echo "       Requires: ./run.sh setup-wine  (one-time setup)"
            exit 1
        fi
        python3 builder/build_cli.py build --platform windows "$@"
        ;;

    setup-wine)
        echo "Setting up Wine builder (Linux → Windows cross-compilation)..."
        chmod +x setup_wine_builder.sh
        ./setup_wine_builder.sh
        ;;

    diagnose)
        echo "Running full diagnostic..."
        python3 diagnose.py
        ;;

    cleanup)
        echo "Running cleanup script..."
        python3 cleanup.py
        ;;

    setup)
        check_setup
        ;;

    help|--help|-h)
        show_help
        ;;

    *)
        echo "Unknown command: $1"
        echo
        show_help
        exit 1
        ;;
esac
