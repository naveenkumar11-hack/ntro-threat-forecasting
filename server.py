import asyncio
import json
import time
import threading
import numpy as np
import torch
import torch.nn as nn
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
from scapy.all import sniff, IP, TCP, UDP

# Import the Active Mitigation Firewall Blocker
from auto_blocker import DynamicFirewall

firewall = DynamicFirewall()
app = FastAPI(title="NTRO Threat Forecasting Core")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 1. PyTorch LSTM Architecture
class AttackForecastWorldModel(nn.Module):
    def __init__(self, input_dim=6, hidden_dim=64, num_layers=2, num_classes=3):
        super(AttackForecastWorldModel, self).__init__()
        self.lstm = nn.LSTM(input_dim, hidden_dim, num_layers, batch_first=True)
        self.classifier = nn.Sequential(
            nn.Linear(hidden_dim, 32),
            nn.ReLU(),
            nn.Linear(32, num_classes)
        )

    def forward(self, x):
        lstm_out, _ = self.lstm(x)
        return self.classifier(lstm_out[:, -1, :])

model = AttackForecastWorldModel()
model.eval()

# 2. Ingestion & Telemetry Buffer
WINDOW_SIZE = 20
packet_window = []
last_timestamp = time.time()
active_connections = set()
stages = ["Normal (Benign)", "Reconnaissance (Port Scan)", "Active Exploitation"]

def extract_features(packet):
    global last_timestamp
    if not packet.haslayer(IP):
        return None, None

    src_ip = packet[IP].src
    current_time = time.time()
    iat = current_time - last_timestamp
    last_timestamp = current_time

    pkt_len = len(packet)
    dst_port = 0
    syn, ack, fin = 0, 0, 0

    if packet.haslayer(TCP):
        dst_port = packet[TCP].dport
        flags = int(packet[TCP].flags)
        syn = 1 if (flags & 0x02) else 0
        ack = 1 if (flags & 0x10) else 0
        fin = 1 if (flags & 0x01) else 0
    elif packet.haslayer(UDP):
        dst_port = packet[UDP].dport

    return [pkt_len, dst_port, syn, ack, fin, iat], src_ip

# 3. Asynchronous Broadcast Queue
event_loop = None

def packet_callback(packet):
    global packet_window, event_loop
    feat, src_ip = extract_features(packet)
    if feat is None:
        return

    packet_window.append(feat)
    if len(packet_window) > WINDOW_SIZE:
        packet_window.pop(0)

    if len(packet_window) == WINDOW_SIZE and event_loop:
        window_arr = np.array(packet_window, dtype=np.float32)
        norm_window = (window_arr - window_arr.mean(axis=0)) / (window_arr.std(axis=0) + 1e-6)
        tensor_input = torch.tensor(norm_window).unsqueeze(0)

        with torch.no_grad():
            logits = model(tensor_input)
            probs = torch.softmax(logits, dim=1).numpy()[0]

        pred_idx = int(np.argmax(probs))
        confidence = float(probs[pred_idx] * 100)

        # --- ACTIVE DEFENSE TRIGGER ---
        is_blocked = False
        if pred_idx in [1, 2] and confidence >= 85.0:
            if src_ip:
                is_blocked = firewall.block_ip(src_ip)

        payload = {
            "timestamp": time.strftime("%H:%M:%S"),
            "src_ip": src_ip,
            "port": feat[1],
            "current_state": "Normal" if pred_idx == 0 else "Anomalous",
            "forecast_stage": stages[pred_idx],
            "confidence": round(confidence, 2),
            "threat_level": "CRITICAL" if pred_idx == 2 else ("WARNING" if pred_idx == 1 else "SAFE"),
            "mitigation_status": "AUTO-BLOCKED" if is_blocked else "MONITORING",
            "xai_factors": {
                "iat_score": float(np.clip(1.0 / (feat[5] + 1e-3) / 100.0, 0.1, 0.95)),
                "port_dispersion": 0.85 if feat[1] in [21, 22, 445, 3389] else 0.2
            }
        }

        asyncio.run_coroutine_threadsafe(broadcast_telemetry(payload), event_loop)

async def broadcast_telemetry(data):
    for ws in list(active_connections):
        try:
            await ws.send_text(json.dumps(data))
        except Exception:
            active_connections.remove(ws)

def start_sniffer():
    sniff(prn=packet_callback, store=0)

# 4. Endpoints & WebSocket Server
@app.on_event("startup")
def startup_event():
    global event_loop
    event_loop = asyncio.get_running_loop()
    threading.Thread(target=start_sniffer, daemon=True).start()

@app.websocket("/ws/telemetry")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    active_connections.add(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        active_connections.remove(websocket)

@app.get("/api/health")
def health_check():
    return {"status": "ONLINE", "pipeline": "Npcap + PyTorch Temporal Model + Active Blocker"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)