#!/bin/bash
# setup_wine_builder.sh
# One-time setup: installs Windows Python + required packages inside Wine
# so that build_cli.py can produce Windows .exe files from a Linux server.
#
# Usage:
#   chmod +x setup_wine_builder.sh
#   ./setup_wine_builder.sh
#
# Then build a Windows agent:
#   ./run.sh build --platform windows --master-sheet YOUR_SHEET_ID

set -e

PYTHON_VERSION="3.11.9"
PYTHON_INSTALLER="python-${PYTHON_VERSION}-amd64.exe"
PYTHON_URL="https://www.python.org/ftp/python/${PYTHON_VERSION}/${PYTHON_INSTALLER}"

WINE_PREFIX="${WINEPREFIX:-$HOME/.wine}"
ARCH="${WINEARCH:-win64}"

echo "========================================"
echo "AptSheet Wine Builder Setup"
echo "========================================"
echo "  Wine prefix : $WINE_PREFIX"
echo "  Architecture: $ARCH"
echo "  Python      : $PYTHON_VERSION"
echo ""

# ── 1. Check Wine ─────────────────────────────────────────────────────────

if ! command -v wine &>/dev/null; then
    echo "[!] Wine not found. Install it first:"
    echo "    Ubuntu/Debian: sudo apt install wine64 wine-binfmt"
    echo "    Fedora:        sudo dnf install wine"
    echo "    Arch:          sudo pacman -S wine"
    exit 1
fi

echo "[✓] Wine: $(wine --version)"

# ── 2. Initialise Wine prefix if needed ───────────────────────────────────

if [ ! -d "$WINE_PREFIX" ]; then
    echo "[*] Initialising Wine prefix..."
    WINEPREFIX="$WINE_PREFIX" WINEARCH="$ARCH" wineboot --init
fi

# ── 3. Download Windows Python installer ──────────────────────────────────

TMPDIR=$(mktemp -d)
trap "rm -rf $TMPDIR" EXIT

echo "[*] Downloading Python $PYTHON_VERSION for Windows..."
if command -v curl &>/dev/null; then
    curl -# -L "$PYTHON_URL" -o "$TMPDIR/$PYTHON_INSTALLER"
elif command -v wget &>/dev/null; then
    wget -q --show-progress "$PYTHON_URL" -O "$TMPDIR/$PYTHON_INSTALLER"
else
    echo "[!] Neither curl nor wget found. Install one and retry."
    exit 1
fi

echo "[✓] Downloaded: $TMPDIR/$PYTHON_INSTALLER"

# ── 4. Install Python in Wine ─────────────────────────────────────────────

echo "[*] Installing Windows Python inside Wine (this takes ~1 minute)..."
WINEPREFIX="$WINE_PREFIX" WINEARCH="$ARCH" WINEDEBUG="-all" \
    wine "$TMPDIR/$PYTHON_INSTALLER" \
    /quiet InstallAllUsers=1 PrependPath=1 Include_test=0

# Find where it installed
WINE_PYTHON=$(find "$WINE_PREFIX/drive_c" -name "python.exe" 2>/dev/null | grep -v "__pycache__" | head -1)

if [ -z "$WINE_PYTHON" ]; then
    echo "[!] Python installation not found in Wine. Did the installer succeed?"
    exit 1
fi

echo "[✓] Installed: $WINE_PYTHON"

# ── 5. Upgrade pip and install required packages ──────────────────────────

echo ""
echo "[*] Installing Python packages inside Wine..."
WINEDEBUG="-all" WINEPREFIX="$WINE_PREFIX" wine "$WINE_PYTHON" \
    -m pip install --upgrade pip --quiet

PACKAGES=(
    "pyinstaller>=6.0.0"
    "gspread>=6.0.0"
    "google-auth>=2.23.0"
    "google-api-python-client>=2.100.0"
    "psutil>=5.9.0"
    "cryptography>=41.0.0"
    "Pillow>=10.0.0"
    "pynput>=1.7.6"
)

for pkg in "${PACKAGES[@]}"; do
    echo "  Installing $pkg..."
    WINEDEBUG="-all" WINEPREFIX="$WINE_PREFIX" wine "$WINE_PYTHON" \
        -m pip install "$pkg" --quiet
done

echo ""
echo "[✓] All packages installed"

# ── 6. Verify PyInstaller ─────────────────────────────────────────────────

echo "[*] Verifying PyInstaller..."
WINEDEBUG="-all" WINEPREFIX="$WINE_PREFIX" wine "$WINE_PYTHON" \
    -m PyInstaller --version

echo ""
echo "========================================"
echo "✅ Wine builder setup complete!"
echo "========================================"
echo ""
echo "Build a Windows .exe:"
echo "  ./run.sh build --platform windows --master-sheet YOUR_SHEET_ID"
echo ""
echo "Or use the CLI:"
echo "  ./run.sh cli"
echo "  aptsheet > build --master-sheet YOUR_SHEET_ID --name sysupdate"
echo ""
echo "Or use the Web UI Builder tab at http://localhost:5000"
echo ""
echo "Note: The first build will be slow (Wine startup + PyInstaller analysis)."
echo "      Subsequent builds reuse Wine's cache and are faster."
