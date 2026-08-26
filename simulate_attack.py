import sys
import time
import urllib.request

TARGET_HOST = "127.0.0.1"
PORT = 8000

# Mode defaults to 'recon' unless passed as an argument (recon or ddos)
mode = sys.argv[1] if len(sys.argv) > 1 else "recon"

print(f"[🔥 SIMULATION ENGINE] Triggering '{mode.upper()}' threat profile on telemetry engine...")

try:
    # 1. Trigger the Attack Mode on FastAPI Server
    url = f"http://{TARGET_HOST}:{PORT}/trigger_attack?mode={mode}"
    req = urllib.request.Request(url, data=b"", method="POST")
    with urllib.request.urlopen(req) as response:
        print(f"[✓] State Activated: {response.read().decode('utf-8')}")

    print("[+] Threat profile active for 15 seconds. Check your dashboard...")
    time.sleep(15)

    # 2. Reset back to Normal / Benign Baseline
    reset_url = f"http://{TARGET_HOST}:{PORT}/reset_baseline"
    req_reset = urllib.request.Request(reset_url, data=b"", method="POST")
    with urllib.request.urlopen(req_reset) as response:
        print(f"[✓] Baseline Restored: {response.read().decode('utf-8')}")

except Exception as e:
    print(f"[!] Connection failed: {e}")
    print("[!] Make sure 'py server.py' is currently running in your first terminal.")