import sys
import time
import requests

HUB_URL = "http://127.0.0.1:8000"

def trigger_simulation(mode: str):
    try:
        if mode == "normal":
            url = f"{HUB_URL}/reset_baseline"
            res = requests.post(url)
        else:
            url = f"{HUB_URL}/trigger_attack?mode={mode}"
            res = requests.post(url)
        print(f"[RED TEAM CLI] Success: {res.json()}")
    except requests.exceptions.ConnectionError:
        print("[RED TEAM CLI] Error: Central SOC Hub (server_hub.py) is not running on port 8000.")

def main():
    print("==============================================")
    print(" NTRO RED TEAM ATTACK INJECTION CLI")
    print("==============================================")
    print("1. Inject MITRE T1046 (Port Reconnaissance Scan)")
    print("2. Inject MITRE T1498 (Volumetric DDoS Flood)")
    print("3. Restore Normal Benign Baseline")
    print("4. Exit")
    print("----------------------------------------------")
    
    while True:
        choice = input("Select an option (1-4): ").strip()
        if choice == "1":
            trigger_simulation("recon")
        elif choice == "2":
            trigger_simulation("ddos")
        elif choice == "3":
            trigger_simulation("normal")
        elif choice == "4":
            print("Exiting Red Team CLI.")
            break
        else:
            print("Invalid selection. Choose 1, 2, 3, or 4.")

if __name__ == "__main__":
    main()