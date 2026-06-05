#!/bin/bash
# Quick start script for Web UI
# Starts the web terminal interface

set -e

SCRIPT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$SCRIPT_DIR"

# Activate venv if it exists
if [ -d "venv" ]; then
    if [ -f "venv/bin/activate" ]; then
        source venv/bin/activate
    elif [ -f "venv/Scripts/activate" ]; then
        source venv/Scripts/activate
    fi
fi

# Check dependencies
echo "Checking dependencies..."
python3 -c "import flask, flask_socketio" 2>/dev/null || {
    echo ""
    echo "❌ ERROR: Flask and flask-socketio not installed"
    echo ""
    echo "Install with:"
    echo "  pip install flask flask-socketio python-socketio gevent gevent-websocket"
    echo ""
    echo "Or install all requirements:"
    echo "  pip install -r requirements.txt"
    echo ""
    exit 1
}

echo ""
echo "═══════════════════════════════════════════════════════════════════"
echo "  🎯 APTSHEET C2 - WEB TERMINAL"
echo "═══════════════════════════════════════════════════════════════════"
echo ""
echo "Starting web server..."
echo ""
echo "  📱 Local:    http://127.0.0.1:5000"
echo "  🌐 Network:  http://$(hostname -I | awk '{print $1}'):5000"
echo ""
echo "Features:"
echo "  ✓ Interactive terminal CLI (same as shell)"
echo "  ✓ Real-time updates"
echo "  ✓ Agent management"
echo "  ✓ Task monitoring"
echo "  ✓ File browser"
echo ""
echo "═══════════════════════════════════════════════════════════════════"
echo ""

python3 server/web_ui.py
