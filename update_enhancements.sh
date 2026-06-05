#!/bin/bash
# AptSheet Enhancement Update Script
# Installs all new dependencies for enhanced features

set -e

echo "╔════════════════════════════════════════════════════════╗"
echo "║     AptSheet C2 Framework - Enhancement Installer     ║"
echo "║                    Version 2.0                         ║"
echo "╚════════════════════════════════════════════════════════╝"
echo

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python 3 not found. Please install Python 3.8+"
    exit 1
fi

echo "✓ Python: $(python3 --version)"
echo

# Detect OS
OS="$(uname -s)"
echo "🖥️  Detected OS: $OS"
echo

# Function to check if package is installed
check_package() {
    python3 -c "import $1" 2>/dev/null
    return $?
}

echo "📦 Checking dependencies..."
echo "─────────────────────────────────────────────────────────"

# Core dependencies
echo -n "  Core (gspread, google-auth)...          "
if check_package gspread && check_package google.auth; then
    echo "✓ Installed"
else
    echo "❌ Missing"
    CORE_MISSING=1
fi

# Encryption
echo -n "  Encryption (cryptography)...             "
if check_package cryptography; then
    echo "✓ Installed"
else
    echo "❌ Missing"
    CRYPTO_MISSING=1
fi

# Screenshots
echo -n "  Screenshots (Pillow)...                  "
if check_package PIL; then
    echo "✓ Installed"
else
    echo "❌ Missing"
    PILLOW_MISSING=1
fi

# Keylogger
echo -n "  Keylogger (pynput)...                    "
if check_package pynput; then
    echo "✓ Installed"
else
    echo "❌ Missing"
    PYNPUT_MISSING=1
fi

# Web UI
echo -n "  Web UI (Flask)...                        "
if check_package flask; then
    echo "✓ Installed"
else
    echo "❌ Missing"
    FLASK_MISSING=1
fi

echo "─────────────────────────────────────────────────────────"
echo

# Offer to install missing packages
if [ ! -z "$CORE_MISSING" ] || [ ! -z "$CRYPTO_MISSING" ] || [ ! -z "$PILLOW_MISSING" ] || [ ! -z "$PYNPUT_MISSING" ] || [ ! -z "$FLASK_MISSING" ]; then
    echo "❌ Some dependencies are missing"
    echo
    read -p "📥 Install all dependencies? [y/N]: " -n 1 -r
    echo

    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo
        echo "🚀 Installing dependencies..."
        echo "─────────────────────────────────────────────────────────"

        # Install from requirements.txt
        if [ -f "requirements.txt" ]; then
            pip3 install -r requirements.txt
            echo "─────────────────────────────────────────────────────────"
            echo "✓ All dependencies installed!"
        else
            echo "❌ requirements.txt not found"
            exit 1
        fi
    else
        echo
        echo "⚠️  Skipped installation. Install manually with:"
        echo "   pip install -r requirements.txt"
        exit 0
    fi
else
    echo "✓ All dependencies installed!"
fi

echo
echo "🎯 Feature Availability:"
echo "─────────────────────────────────────────────────────────"
echo "  ✓ Code obfuscation        (agent/obfuscation.py)"
echo "  ✓ AES encryption          (common/crypto.py)"
echo "  ✓ Screenshot capture      (agent/modules/screenshot.py)"
echo "  ✓ Keylogger              (agent/modules/keylogger.py)"
echo "  ✓ Persistence            (agent/persistence.py)"
echo "  ✓ Self-update            (agent/self_update.py)"
echo "  ✓ Web UI                 (server/web_ui.py)"
echo "─────────────────────────────────────────────────────────"

echo
echo "📚 Documentation:"
echo "   • Feature guide:     ENHANCEMENTS.md"
echo "   • Quick reference:   ENHANCEMENTS_SUMMARY.md"
echo "   • Setup guide:       SETUP.md"
echo

echo "🚀 Quick Start:"
echo "   # Test encryption"
echo "   python3 common/crypto.py"
echo
echo "   # Start Web UI"
echo "   python3 server/web_ui.py"
echo
echo "   # View dashboard"
echo "   open http://127.0.0.1:5000"
echo

echo "✅ Enhancement installation complete!"
echo
echo "⚠️  IMPORTANT REMINDERS:"
echo "   • Educational use only"
echo "   • Get authorization before deployment"
echo "   • Test in isolated environments"
echo "   • Follow ethical hacking guidelines"
echo
