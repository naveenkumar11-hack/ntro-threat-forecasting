import time
import socket

# Target localhost (safe local testing)
TARGET_HOST = "127.0.0.1"
# Target common vulnerable/recon ports
PORTS_TO_PROBE = [21, 22, 23, 25, 53, 80, 110, 135, 139, 143, 443, 445, 1433, 3306, 3389, 5432, 8080, 8443]

def run_simulated_port_scan():
    print("\n" + "!" * 60)
    print("  [ATTACK SIMULATION] INITIATING RECONNAISSANCE PROBE")
    print("!" * 60)
    print(f"[*] Target: {TARGET_HOST}")
    print("[*] Firing rapid TCP SYN/Connect connection bursts...\n")
    
    # Rapid burst loop to generate anomaly patterns
    for round_num in range(1, 4):
        print(f"[>] Attack Wave {round_num}/3 starting...")
        for port in PORTS_TO_PROBE:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(0.05)
            try:
                s.connect((TARGET_HOST, port))
            except Exception:
                pass  # Probing ports generates the exact packet flags needed
            finally:
                s.close()
            time.sleep(0.01)  # High-frequency packet generation
        time.sleep(1)

    print("\n" + "=" * 60)
    print("  [SIMULATION COMPLETE] Check your Live Defense Terminal!")
    print("=" * 60 + "\n")

if __name__ == "__main__":
    run_simulated_port_scan()