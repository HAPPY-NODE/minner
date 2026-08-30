#!/usr/bin/env python3
"""
Bot.py - Complete Miner Bot
Sab kuch is file ma hai
"""

import hashlib
import time
import os
import sys
import json
import signal
import subprocess
import threading
from datetime import datetime
from pathlib import Path

# ============================================
# CONFIGURATION - Yahan apni details daalo
# ============================================
CONFIG = {
    "wallet": "YOUR_WALLET_ADDRESS_HERE",
    "pool": "pool.example.com:3333",
    "worker": "worker1",
    "difficulty": 4,
    "algo": "randomx",
    "log_dir": "/var/log/miner",
    "config_file": "/opt/edu-miner/config.json"
}

# ============================================
# COLORS
# ============================================
class Colors:
    RED = '\033[0;31m'
    GREEN = '\033[0;32m'
    YELLOW = '\033[1;33m'
    CYAN = '\033[0;36m'
    PURPLE = '\033[0;35m'
    NC = '\033[0m'

# ============================================
# MINER CLASS
# ============================================
class Miner:
    def __init__(self):
        self.difficulty = CONFIG["difficulty"]
        self.hash_count = 0
        self.start_time = None
        self.running = True
        self.blocks_mined = 0
        self.pid_file = "/var/run/miner.pid"

    def calculate_hash(self, data, nonce):
        block_string = f"{data}{nonce}"
        return hashlib.sha256(block_string.encode()).hexdigest()

    def mine_block(self, data):
        nonce = 0
        target = "0" * self.difficulty

        while self.running:
            hash_result = self.calculate_hash(data, nonce)
            self.hash_count += 1

            if hash_result[:self.difficulty] == target:
                return nonce, hash_result

            nonce += 1

            if self.hash_count % 10000 == 0:
                self.show_progress(nonce, hash_result)

        return None, None

    def show_progress(self, nonce, current_hash):
        elapsed = time.time() - self.start_time
        hashrate = self.hash_count / elapsed if elapsed > 0 else 0

        print(f"\r{Colors.CYAN}Nonce: {nonce:,} | "
              f"Hashrate: {hashrate:.2f} H/s | "
              f"Hash: {current_hash[:16]}...{Colors.NC}", end="", flush=True)

    def start_mining(self):
        print(f"""
{Colors.CYAN}╔══════════════════════════════════════════╗
║         BOT.PY MINER STARTED             ║
╚══════════════════════════════════════════╝{Colors.NC}

{Colors.YELLOW}Wallet: {CONFIG['wallet']}{Colors.NC}
{Colors.YELLOW}Pool:   {CONFIG['pool']}{Colors.NC}
{Colors.YELLOW}Worker: {CONFIG['worker']}{Colors.NC}
{Colors.YELLOW}Diff:   {CONFIG['difficulty']}{Colors.NC}

{Colors.GREEN}Mining started... (Ctrl+C to stop){Colors.NC}
""")

        self.write_pid()
        self.start_time = time.time()
        block_number = 1

        while self.running:
            data = f"Block {block_number} - {datetime.now()}"
            print(f"\n{Colors.YELLOW}Mining block {block_number}...{Colors.NC}")

            nonce, hash_result = self.mine_block(data)

            if nonce and self.running:
                self.blocks_mined += 1
                elapsed = time.time() - self.start_time
                hashrate = self.hash_count / elapsed if elapsed > 0 else 0

                print(f"""
{Colors.GREEN}✓ Block Mined Successfully!{Colors.NC}
  Block:    {block_number}
  Nonce:    {nonce}
  Hash:     {hash_result}
  Time:     {elapsed:.2f}s
  Speed:    {hashrate:.2f} H/s
  Total:    {self.hash_count:,} hashes
""")

                self.save_log(block_number, nonce, hash_result, hashrate)
                block_number += 1
                time.sleep(1)

        self.cleanup()

    def save_log(self, block, nonce, hash_val, hashrate):
        log_dir = CONFIG["log_dir"]
        os.makedirs(log_dir, exist_ok=True)

        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "block": block,
            "nonce": nonce,
            "hash": hash_val,
            "hashrate": hashrate,
            "wallet": CONFIG["wallet"]
        }

        log_file = os.path.join(log_dir, "mining_log.json")
        with open(log_file, "a") as f:
            f.write(json.dumps(log_entry) + "\n")

    def write_pid(self):
        with open(self.pid_file, "w") as f:
            f.write(str(os.getpid()))

    def cleanup(self):
        if os.path.exists(self.pid_file):
            os.remove(self.pid_file)
        print(f"\n{Colors.YELLOW}Mining stopped.{Colors.NC}")
        if self.start_time:
            elapsed = time.time() - self.start_time
            hashrate = self.hash_count / elapsed if elapsed > 0 else 0
            print(f"Total time: {elapsed:.2f}s")
            print(f"Total hashes: {self.hash_count:,}")
            print(f"Blocks mined: {self.blocks_mined}")
            print(f"Avg hashrate: {hashrate:.2f} H/s")

    def stop(self):
        self.running = False

    def status(self):
        print(f"""
{Colors.CYAN}╔══════════════════════════════════════════╗
║           MINER STATUS                    ║
╚══════════════════════════════════════════╝{Colors.NC}
""")

        # Check if running
        if os.path.exists(self.pid_file):
            with open(self.pid_file, "r") as f:
                pid = f.read().strip()
            try:
                os.kill(int(pid), 0)
                print(f"{Colors.GREEN}✓ Miner is RUNNING (PID: {pid}){Colors.NC}")
            except:
                print(f"{Colors.RED}✗ Miner is STOPPED{Colors.NC}")
        else:
            print(f"{Colors.RED}✗ Miner is STOPPED{Colors.NC}")

        # System info
        print(f"\n{Colors.YELLOW}=== System Info ==={Colors.NC}")
        os.system("free -h | grep Mem")
        os.system("mpstat 1 1 2>/dev/null | tail -1 || echo 'CPU: N/A'")

        # Log info
        log_file = os.path.join(CONFIG["log_dir"], "mining_log.json")
        if os.path.exists(log_file):
            with open(log_file, "r") as f:
                lines = f.readlines()
            print(f"\n{Colors.YELLOW}=== Mining Stats ==={Colors.NC}")
            print(f"Total blocks mined: {len(lines)}")
            if lines:
                last = json.loads(lines[-1])
                print(f"Last block: {last['block']}")
                print(f"Last hash: {last['hash'][:32]}...")

    def monitor(self):
        print(f"""
{Colors.CYAN}╔══════════════════════════════════════════╗
║        MINER MONITOR DASHBOARD            ║
╚══════════════════════════════════════════╝{Colors.NC}
""")

        while True:
            try:
                os.system("clear")
                print(f"{Colors.CYAN}╔══════════════════════════════════════════════╗")
                print(f"║         BOT.PY MONITOR DASHBOARD             ║")
                print(f"╚══════════════════════════════════════════════╝{Colors.NC}")
                print()

                print(f"{Colors.YELLOW}=== SYSTEM ==={Colors.NC}")
                os.system("hostname")
                os.system("uptime -p")
                print()

                print(f"{Colors.YELLOW}=== CPU ==={Colors.NC}")
                os.system("mpstat 1 1 2>/dev/null | tail -1 || top -bn1 | grep 'Cpu(s)'")
                print()

                print(f"{Colors.YELLOW}=== MEMORY ==={Colors.NC}")
                os.system("free -h | grep -E 'Mem|Swap'")
                print()

                print(f"{Colors.YELLOW}=== DISK ==={Colors.NC}")
                os.system("df -h / | tail -1")
                print()

                print(f"{Colors.YELLOW}=== MINER PROCESS ==={Colors.NC}")
                os.system("ps aux | grep -E 'bot.py|python.*miner' | grep -v grep || echo 'Not running'")
                print()

                print(f"{Colors.YELLOW}=== NETWORK ==={Colors.NC}")
                os.system("curl -s ifconfig.me 2>/dev/null || echo 'N/A'")
                print()

                print(f"{Colors.CYAN}Press Ctrl+C to exit{Colors.NC}")
                time.sleep(5)
            except KeyboardInterrupt:
                break

    def create_config(self):
        config = {
            "wallet": CONFIG["wallet"],
            "pool": CONFIG["pool"],
            "worker": CONFIG["worker"],
            "difficulty": CONFIG["difficulty"],
            "algo": CONFIG["algo"]
        }

        os.makedirs(os.path.dirname(CONFIG["config_file"]), exist_ok=True)
        with open(CONFIG["config_file"], "w") as f:
            json.dump(config, f, indent=4)

        print(f"{Colors.GREEN}Config created at {CONFIG['config_file']}{Colors.NC}")

    def generate_service(self):
        service = """[Unit]
Description=Educational Miner
After=network.target

[Service]
Type=simple
User=root
WorkingDirectory=/opt/edu-miner
ExecStart=/usr/bin/python3 /opt/edu-miner/bot.py start
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
"""

        service_file = "/etc/systemd/system/edu-miner.service"
        with open(service_file, "w") as f:
            f.write(service)

        os.system("systemctl daemon-reload")
        print(f"{Colors.GREEN}Service created at {service_file}{Colors.NC}")

# ============================================
# SIGNAL HANDLER
# ============================================
miner = Miner()

def signal_handler(sig, frame):
    miner.stop()
    sys.exit(0)

signal.signal(signal.SIGINT, signal_handler)
signal.signal(signal.SIGTERM, signal_handler)

# ============================================
# MAIN
# ============================================
def print_banner():
    print(f"""
{Colors.CYAN}╔══════════════════════════════════════════╗
║          BOT.PY - MINER BOT              ║
║       Educational Purpose Only           ║
╚══════════════════════════════════════════╝{Colors.NC}
""")

def print_help():
    print(f"""
{Colors.YELLOW}Usage:{Colors.NC}
    python3 bot.py [command]

{Colors.YELLOW}Commands:{Colors.NC}
    start       Start mining
    stop        Stop mining
    status      Check status
    monitor     Real-time dashboard
    config      Create config file
    service     Create systemd service
    help        Show this help

{Colors.YELLOW}Examples:{Colors.NC}
    python3 bot.py start
    python3 bot.py monitor
    python3 bot.py status
""")

if __name__ == "__main__":
    print_banner()

    if len(sys.argv) < 2:
        print_help()
        sys.exit(0)

    command = sys.argv[1].lower()

    if command == "start":
        miner.start_mining()
    elif command == "stop":
        miner.stop()
    elif command == "status":
        miner.status()
    elif command == "monitor":
        miner.monitor()
    elif command == "config":
        miner.create_config()
    elif command == "service":
        miner.generate_service()
    elif command == "help":
        print_help()
    else:
        print(f"{Colors.RED}Unknown command: {command}{Colors.NC}")
        print_help()
