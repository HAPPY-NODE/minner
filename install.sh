#!/bin/bash

# ============================================
# One-Click Miner Installer
# Sab kuch automatically install karega
# ============================================

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
CYAN='\033[0;36m'
NC='\033[0m'

MINER_DIR="/opt/edu-miner"
BOT_FILE="bot.py"

echo -e "${CYAN}"
echo "╔══════════════════════════════════════════╗"
echo "║     Miner Installer - Single Click       ║"
echo "╚══════════════════════════════════════════╝"
echo -e "${NC}"

# Check root
if [ "$EUID" -ne 0 ]; then
    echo -e "${RED}[ERROR] Run as root: sudo bash install.sh${NC}"
    exit 1
fi

# Step 0: Kill existing apt processes
echo -e "${YELLOW}[*] Cleaning apt locks...${NC}"
kill -9 4831 2>/dev/null || true
rm -f /var/lib/dpkg/lock-frontend
rm -f /var/lib/dpkg/lock
rm -f /var/lib/apt/lists/lock
rm -f /var/cache/apt/archives/lock
dpkg --configure -a 2>/dev/null || true

# Step 1: System Update
echo -e "${YELLOW}[1/7] System update...${NC}"
apt-get update -qq
apt-get upgrade -y -qq

# Step 2: Build Tools
echo -e "${YELLOW}[2/7] Build tools install...${NC}"
apt-get install -y -qq build-essential gcc g++ make cmake git wget curl unzip tar

# Step 3: Python & Pip
echo -e "${YELLOW}[3/7] Python install...${NC}"
apt-get install -y -qq python3 python3-pip python3-dev python3-venv python3-setuptools
python3 -m pip install --upgrade pip --break-system-packages --quiet

# Step 4: Python Libraries
echo -e "${YELLOW}[4/7] Python libraries install...${NC}"
pip3 install --break-system-packages --quiet requests psutil colorama tabulate cpuinfo websocket-client

# Step 5: System Utilities
echo -e "${YELLOW}[5/7] System utilities install...${NC}"
apt-get install -y -qq screen tmux htop iotop sysstat net-tools jq monit supervisor logrotate

# Step 6: Network Tools
echo -e "${YELLOW}[6/7] Network tools install...${NC}"
apt-get install -y -qq openssh-server ufw fail2ban dnsutils traceroute

# Step 7: Miner Setup
echo -e "${YELLOW}[7/7] Miner setup...${NC}"
mkdir -p $MINER_DIR
mkdir -p /var/log/miner

# Copy bot.py
if [ -f "$BOT_FILE" ]; then
    cp $BOT_FILE $MINER_DIR/
else
    echo -e "${RED}[ERROR] $BOT_FILE not found!${NC}"
    exit 1
fi

# Create systemd service
cat > /etc/systemd/system/edu-miner.service << EOF
[Unit]
Description=Educational Miner
After=network.target
Wants=network-online.target

[Service]
Type=simple
User=root
WorkingDirectory=$MINER_DIR
ExecStart=/usr/bin/python3 $MINER_DIR/bot.py
Restart=always
RestartSec=10
StandardOutput=append:/var/log/miner/miner.log
StandardError=append:/var/log/miner/miner-error.log

[Install]
WantedBy=multi-user.target
EOF

# Create logrotate config
cat > /etc/logrotate.d/miner << EOF
/var/log/miner/*.log {
    daily
    rotate 7
    compress
    delaycompress
    missingok
    notifempty
    create 0640 root root
}
EOF

chmod +x $MINER_DIR/bot.py
systemctl daemon-reload

echo -e "\n${GREEN}╔══════════════════════════════════════════╗"
echo -e "║        Installation Complete!            ║"
echo -e "╚══════════════════════════════════════════╝${NC}"
echo ""
echo -e "${CYAN}Installed Packages:${NC}"
echo "  ✓ gcc, g++, make, cmake"
echo "  ✓ git, wget, curl"
echo "  ✓ python3, pip3"
echo "  ✓ requests, psutil, colorama, tabulate"
echo "  ✓ screen, tmux, htop"
echo "  ✓ net-tools, jq"
echo "  ✓ fail2ban, ufw"
echo ""
echo -e "${CYAN}Commands:${NC}"
echo "  sudo systemctl start edu-miner    - Start"
echo "  sudo systemctl stop edu-miner     - Stop"
echo "  sudo systemctl status edu-miner   - Status"
echo "  sudo journalctl -u edu-miner -f   - Logs"
echo ""
echo -e "${CYAN}Bot Commands:${NC}"
echo "  python3 $MINER_DIR/bot.py start   - Start mining"
echo "  python3 $MINER_DIR/bot.py stop    - Stop mining"
echo "  python3 $MINER_DIR/bot.py status  - Status"
echo "  python3 $MINER_DIR/bot.py monitor - Dashboard"
echo ""
echo -e "${YELLOW}⚠ Edit bot.py first to set your wallet!${NC}"
