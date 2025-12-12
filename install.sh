#!/bin/bash
#
# ╔══════════════════════════════════════════════════════════════════════════════╗
# ║                     NAVNEET'S GPU SWITCHER - INSTALLER                       ║
# ║                                                                              ║
# ║  Made with ❤️ by Navneet Singh                                               ║
# ╚══════════════════════════════════════════════════════════════════════════════╝
#

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
CYAN='\033[0;36m'
NC='\033[0m' # No Color

# Installation directory
INSTALL_DIR="$HOME/.local/share/navneets-gpu-switcher"
BIN_DIR="$HOME/.local/bin"
DESKTOP_DIR="$HOME/.local/share/applications"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

echo -e "${PURPLE}"
echo "╔══════════════════════════════════════════════════════════════════════════════╗"
echo "║                     NAVNEET'S GPU SWITCHER - INSTALLER                       ║"
echo "║                                                                              ║"
echo "║  Made with ❤️ by Navneet Singh                                               ║"
echo "╚══════════════════════════════════════════════════════════════════════════════╝"
echo -e "${NC}"

echo -e "${CYAN}[1/5]${NC} Checking system requirements..."

# Check if running on Linux
if [[ "$OSTYPE" != "linux-gnu"* ]]; then
    echo -e "${RED}Error: This script only works on Linux systems${NC}"
    exit 1
fi

# Check for Python 3
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}Error: Python 3 is required but not installed${NC}"
    echo -e "${YELLOW}Install with: sudo apt install python3${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Python 3 found${NC}"

echo -e "${CYAN}[2/5]${NC} Installing system dependencies..."

# Detect package manager and install dependencies
if command -v apt &> /dev/null; then
    echo -e "${YELLOW}Detected Debian/Ubuntu/Kali - using apt${NC}"
    sudo apt update
    sudo apt install -y python3-gi python3-gi-cairo gir1.2-gtk-3.0 python3-pip
elif command -v dnf &> /dev/null; then
    echo -e "${YELLOW}Detected Fedora - using dnf${NC}"
    sudo dnf install -y python3-gobject gtk3 python3-pip
elif command -v pacman &> /dev/null; then
    echo -e "${YELLOW}Detected Arch - using pacman${NC}"
    sudo pacman -S --noconfirm python-gobject gtk3 python-pip
else
    echo -e "${YELLOW}Unknown package manager. Please install manually:${NC}"
    echo "  - python3-gi (PyGObject)"
    echo "  - gir1.2-gtk-3.0"
    echo "  - python3-pip"
fi

echo -e "${GREEN}✓ System dependencies installed${NC}"

echo -e "${CYAN}[3/5]${NC} Installing envycontrol for GPU switching..."

# Install envycontrol
if ! command -v envycontrol &> /dev/null; then
    sudo pip3 install envycontrol
    echo -e "${GREEN}✓ envycontrol installed${NC}"
else
    echo -e "${GREEN}✓ envycontrol already installed${NC}"
fi

echo -e "${CYAN}[4/5]${NC} Installing Navneet's GPU Switcher..."

# Create directories
mkdir -p "$INSTALL_DIR"
mkdir -p "$BIN_DIR"
mkdir -p "$DESKTOP_DIR"

# Copy the main script - look for it in parent directory or current directory
if [ -f "$SCRIPT_DIR/../navneets-gpu-switch.py" ]; then
    cp "$SCRIPT_DIR/../navneets-gpu-switch.py" "$INSTALL_DIR/navneets-gpu-switch.py"
elif [ -f "$SCRIPT_DIR/navneets-gpu-switch.py" ]; then
    cp "$SCRIPT_DIR/navneets-gpu-switch.py" "$INSTALL_DIR/navneets-gpu-switch.py"
elif [ -f "./navneets-gpu-switch.py" ]; then
    cp "./navneets-gpu-switch.py" "$INSTALL_DIR/navneets-gpu-switch.py"
else
    echo -e "${RED}Error: navneets-gpu-switch.py not found!${NC}"
    echo -e "${YELLOW}Make sure navneets-gpu-switch.py is in the same directory or parent directory${NC}"
    exit 1
fi

chmod +x "$INSTALL_DIR/navneets-gpu-switch.py"

# Create launcher script in bin
cat > "$BIN_DIR/gpu-switcher" << 'EOF'
#!/bin/bash
# Navneet's GPU Switcher Launcher
# Made with ❤️ by Navneet Singh
python3 "$HOME/.local/share/navneets-gpu-switcher/navneets-gpu-switch.py" "$@"
EOF

chmod +x "$BIN_DIR/gpu-switcher"

echo -e "${GREEN}✓ GPU Switcher installed to $INSTALL_DIR${NC}"

echo -e "${CYAN}[5/5]${NC} Creating desktop entry..."

# Create desktop entry with icon
cat > "$DESKTOP_DIR/navneets-gpu-switcher.desktop" << EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=Navneet's GPU Switcher
GenericName=GPU Manager
Comment=Manage NVIDIA Optimus GPU - Made with ❤️ by Navneet Singh
Exec=python3 $INSTALL_DIR/navneets-gpu-switch.py
Icon=nvidia-settings
Terminal=false
Categories=System;Settings;HardwareSettings;
Keywords=gpu;nvidia;intel;optimus;graphics;switch;
StartupNotify=true
StartupWMClass=gpu-switcher
EOF

# Update desktop database
if command -v update-desktop-database &> /dev/null; then
    update-desktop-database "$DESKTOP_DIR" 2>/dev/null || true
fi

echo -e "${GREEN}✓ Desktop entry created${NC}"

# Add ~/.local/bin to PATH if not already there
if [[ ":$PATH:" != *":$HOME/.local/bin:"* ]]; then
    echo -e "${YELLOW}Adding ~/.local/bin to PATH...${NC}"
    echo 'export PATH="$HOME/.local/bin:$PATH"' >> "$HOME/.bashrc"
    echo -e "${YELLOW}Run 'source ~/.bashrc' or restart terminal to use 'gpu-switcher' command${NC}"
fi

echo ""
echo -e "${GREEN}╔══════════════════════════════════════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║                     INSTALLATION COMPLETE! ✓                                ║${NC}"
echo -e "${GREEN}╚══════════════════════════════════════════════════════════════════════════════╝${NC}"
echo ""
echo -e "${CYAN}You can now launch the GPU Switcher:${NC}"
echo ""
echo -e "  ${YELLOW}Option 1:${NC} Search for 'Navneet's GPU Switcher' in your app menu"
echo -e "  ${YELLOW}Option 2:${NC} Run ${GREEN}gpu-switcher${NC} in terminal"
echo -e "  ${YELLOW}Option 3:${NC} Run ${GREEN}python3 $INSTALL_DIR/navneets-gpu-switch.py${NC}"
echo ""
echo -e "${PURPLE}Made with ❤️ by Navneet Singh${NC}"
echo ""

# Ask to launch now
read -p "Launch GPU Switcher now? (y/n) " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    python3 "$INSTALL_DIR/navneets-gpu-switch.py" &
fi
