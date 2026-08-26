import time
import socket
import random
import sys

TARGET_HOST = "127.0.0.1"
TARGET_PORT = 8000

mode = sys.argv[1] if len(sys.argv) > 1 else "port_scan"

print(f"[🔥 SIMULATION ENGINE] Starting attack mode: '{mode.upper()}' against {TARGET_HOST}...")

if mode == "ddos":
    ports = [80, 443, 8080]
    for i in range(40):
        target = random.choice(ports)
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(0.02)
            s.connect_ex((TARGET_HOST, target))
            s.close()
        except:
            pass
        print(f"  [DDOS SYN-FLOOD] Streamed rapid burst -> Port {target}")
        time.sleep(0.03)

elif mode == "ssh_brute":
    for i in range(25):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(0.05)
            s.connect_ex((TARGET_HOST, 22))
            s.close()
        except:
            pass
        print(f"  [SSH BRUTE FORCE] Rapid authentication retry -> Port 22")
        time.sleep(0.08)

else:
    # Default Port Scan
    recon_ports = [21, 22, 23, 25, 53, 80, 110, 135, 139, 443, 445, 1433, 3306, 3389, 8080]
    for port in recon_ports:
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(0.05)
            s.connect_ex((TARGET_HOST, port))
            s.close()
        except:
            pass
        print(f"  [PROBING] Targeted port scan -> Port {port}")
        time.sleep(0.1)

print("[✓ SIMULATION ENGINE] Sequence complete. Threat trajectory injected into pipeline.")