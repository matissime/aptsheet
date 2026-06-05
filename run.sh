#!/bin/bash
# AptSheet Convenience Runner
# Updated: 2026-06-05

set -e

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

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
  cli [CMD]       Access C2 CLI (default: list agents)
  list            List all registered agents
  show AGENT      Show agent details and tasks
  task AGENT CMD  Task an agent with command
  retrieve        Retrieve files from all agents
  files           List reconstructed files

Utility Commands:
  setup           Check setup and dependencies
  diagnose        Run full diagnostic check
  build           Build agent executable
  cleanup         Clean all sheets and runtime data (preserves credentials)
  help            Show this help message

Examples:
  ./run.sh start-server              # Start server daemon
  ./run.sh server-status             # Check server status
  ./run.sh agent                     # Start agent
  ./run.sh list                      # List agents
  ./run.sh task abc123 sysinfo       # Task agent
  ./run.sh retrieve                  # Get all files
  ./run.sh build                     # Build agent executable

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
        echo "   Run: pip install -r requirements.txt"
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
    echo "Next steps:"
    echo "  1. Install dependencies: pip install -r requirements.txt"
    echo "  2. Add credentials to keys/ folder"
    echo "  3. Start server: ./run.sh start-server"
    echo "  4. Check docs/QUICKSTART.md for details"
}

case "${1:-help}" in
    start-server)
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
        echo "Starting C2 server (foreground mode)..."
        python3 run_server.py
        ;;

    agent)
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
        shift
        if [ $# -eq 0 ]; then
            python3 server/cli.py list
        else
            python3 server/cli.py "$@"
        fi
        ;;

    list)
        echo "Listing registered agents..."
        python3 server/cli.py list
        ;;

    show)
        if [ -z "$2" ]; then
            echo "Error: Agent ID required"
            echo "Usage: ./run.sh show AGENT_ID"
            exit 1
        fi
        python3 server/cli.py show "$2"
        ;;

    task)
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
        echo "Retrieving files from agents..."
        if [ -n "$2" ]; then
            python3 server/cli.py retrieve --agent "$2"
        else
            python3 server/cli.py retrieve
        fi
        ;;

    files)
        echo "Listing reconstructed files..."
        python3 server/cli.py files
        ;;

    build)
        shift
        echo "Building agent executable..."
        if [ $# -eq 0 ]; then
            python3 builder/build_cli.py build --help
        else
            python3 builder/build_cli.py "$@"
        fi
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
