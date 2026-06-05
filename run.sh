#!/bin/bash
# AptSheet Convenience Runner

set -e

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

show_help() {
    cat << EOF
AptSheet C2 Framework - Quick Runner

Usage: ./run.sh [command]

Commands:
  server          Start C2 server daemon
  agent           Start agent daemon
  agent-once CMD  Run single agent command (e.g., agent-once sysinfo)
  cli             Access C2 CLI
  list            List all agents
  show AGENT      Show agent details
  task AGENT CMD  Task an agent (e.g., task abc123 sysinfo)
  retrieve        Retrieve files from all agents
  files           List reconstructed files
  setup           Check setup and dependencies
  help            Show this help message

Examples:
  ./run.sh server                    # Start C2 server
  ./run.sh agent                     # Start agent
  ./run.sh list                      # List agents
  ./run.sh task abc123 sysinfo       # Task agent
  ./run.sh retrieve                  # Get all files

EOF
}

check_setup() {
    echo "Checking AptSheet setup..."
    echo

    # Check Python
    if command -v python3 &> /dev/null; then
        echo "✓ Python: $(python3 --version)"
    else
        echo "✗ Python 3 not found"
        exit 1
    fi

    # Check dependencies
    if python3 -c "import gspread" 2>/dev/null; then
        echo "✓ gspread installed"
    else
        echo "✗ gspread not installed (run: pip install -r requirements.txt)"
    fi

    # Check credentials
    if [ -f "credentials/agent_service_account.json" ]; then
        echo "✓ Agent credentials found"
    else
        echo "✗ Agent credentials missing (see SETUP.md)"
    fi

    if [ -f "credentials/c2_service_account.json" ]; then
        echo "✓ C2 credentials found"
    else
        echo "✗ C2 credentials missing (see SETUP.md)"
    fi

    # Check config
    if grep -q "1hI8dd_Mkn0d90uzi0cP_ih3D7IbrbK5P8cDNoxKfZ4U" common/config.py; then
        echo "⚠ Using default MASTER_SHEET_ID (update in common/config.py)"
    else
        echo "✓ MASTER_SHEET_ID configured"
    fi

    echo
    echo "Setup check complete. See QUICKSTART.md for full setup."
}

case "${1:-help}" in
    server)
        echo "Starting C2 server..."
        python3 server/server.py
        ;;

    agent)
        if [ -n "$2" ]; then
            shift
            echo "Starting agent with args: $@"
            python3 agent/agent.py "$@"
        else
            echo "Starting agent daemon..."
            python3 agent/agent.py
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
        python3 agent/agent.py --once "$@"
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
        echo "Listing agents..."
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
        echo "Retrieving files from all agents..."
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
