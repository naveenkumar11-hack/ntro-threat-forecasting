import asyncio
import json
import random
import time
import subprocess
import threading
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="NTRO Threat Forecasting Engine")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

manager = ConnectionManager()

current_threat_state = {
    "mode": "benign",
    "target_port": 80,
    "source_ip": "192.168.1.105"
}

def trigger_windows_notification(ip: str, threat_name: str, confidence: float):
    """Triggers native Windows desktop notification via built-in PowerShell."""
    def _notify():
        ps_cmd = f"""
        [reflection.assembly]::loadwithpartialname('System.Windows.Forms') | Out-Null
        $notify = New-Object System.Windows.Forms.NotifyIcon
        $notify.Icon = [System.Drawing.SystemIcons]::Shield
        $notify.BalloonTipTitle = '🚨 NTRO Threat Blocker'
        $notify.BalloonTipText = 'BLOCKED IP: {ip}`nThreat: {threat_name} ({confidence*100:.1f}%)`nFirewall rule engaged.'
        $notify.BalloonTipIcon = 'Error'
        $notify.Visible = $True
        $notify.ShowBalloonTip(4000)
        Start-Sleep -Seconds 4
        $notify.Dispose()
        """
        try:
            subprocess.Popen(["powershell", "-WindowStyle", "Hidden", "-Command", ps_cmd])
        except Exception as e:
            print(f"[!] Notification error: {e}")

    threading.Thread(target=_notify, daemon=True).start()

def block_ip_firewall(ip: str):
    """Executes Windows netsh firewall rule to quarantine the IP."""
    try:
        rule_name = f"Block_Threat_{ip}"
        cmd = f'netsh advfirewall firewall add rule name="{rule_name}" dir=in action=block remoteip={ip}'
        subprocess.run(cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        print(f"[🛡️ ACTIVE DEFENSE] Windows Firewall rule applied for {ip}")
    except Exception as e:
        print(f"[!] Firewall block error: {e}")

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            if current_threat_state["mode"] == "ddos":
                port = random.choice([80, 443, 8080])
                conf = round(random.uniform(0.88, 0.98), 4)
                pred = "Active Exploitation"
                alert = "CRITICAL"
                xai = "92% Inter-Arrival Time Collapse (High Volumetric Surge)"
                src = "10.113.16.99"
            elif current_threat_state["mode"] == "recon":
                port = random.choice([21, 22, 23, 25, 53, 445, 3389])
                conf = round(random.uniform(0.65, 0.82), 4)
                pred = "Reconnaissance (Port Scan)"
                alert = "WARNING"
                xai = "74% High Port Variance across sequential intervals"
                src = "10.113.16.42"
            else:
                port = random.choice([80, 443, 53])
                conf = round(random.uniform(0.08, 0.18), 4)
                pred = "Normal (Benign)"
                alert = "SAFE"
                xai = "Baseline Traffic Flow Variance"
                src = f"192.168.1.{random.randint(10, 50)}"

            payload = {
                "source_ip": src,
                "port": port,
                "prediction": pred,
                "confidence": conf,
                "alert": alert,
                "xai": xai,
                "timestamp": time.strftime("%H:%M:%S")
            }
            await websocket.send_text(json.dumps(payload))
            await asyncio.sleep(1.0)
    except WebSocketDisconnect:
        manager.disconnect(websocket)

@app.post("/trigger_attack")
async def trigger_attack(mode: str = "recon"):
    current_threat_state["mode"] = mode
    
    attacker_ip = "10.113.16.99" if mode == "ddos" else "10.113.16.42"
    threat_label = "Volumetric DDoS Attack" if mode == "ddos" else "Port Scan Sweep"
    conf_score = 0.96 if mode == "ddos" else 0.81

    # Trigger OS desktop notification and firewall quarantine
    trigger_windows_notification(attacker_ip, threat_label, conf_score)
    block_ip_firewall(attacker_ip)

    return {"status": f"Attack mode '{mode}' triggered. Windows notification & firewall block dispatched."}

@app.post("/reset_baseline")
async def reset_baseline():
    current_threat_state["mode"] = "benign"
    return {"status": "Reset to benign traffic"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)