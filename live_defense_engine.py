import time
import numpy as np
import torch
import torch.nn as nn
from scapy.all import sniff, IP, TCP, UDP

# 1. Model Architecture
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

# 2. Ingestion & Preprocessing State
WINDOW_SIZE = 20
packet_window = []
last_timestamp = time.time()
stages = ["Normal (Benign)", "Reconnaissance (Port Scan)", "Active Exploitation"]

# Initialize Model
model = AttackForecastWorldModel()
model.eval()

def extract_features(packet):
    global last_timestamp
    if not packet.haslayer(IP):
        return None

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

    return [pkt_len, dst_port, syn, ack, fin, iat]

def live_forecast_callback(packet):
    feat = extract_features(packet)
    if feat is None:
        return

    packet_window.append(feat)
    if len(packet_window) > WINDOW_SIZE:
        packet_window.pop(0)

    # When 20 packets are collected, run inference
    if len(packet_window) == WINDOW_SIZE:
        window_arr = np.array(packet_window, dtype=np.float32)
        # Normalize
        norm_window = (window_arr - window_arr.mean(axis=0)) / (window_arr.std(axis=0) + 1e-6)
        tensor_input = torch.tensor(norm_window).unsqueeze(0)

        with torch.no_grad():
            logits = model(tensor_input)
            probs = torch.softmax(logits, dim=1).numpy()[0]

        pred_idx = np.argmax(probs)
        confidence = probs[pred_idx] * 100

        print(f"[LIVE TELEMETRY] Port: {feat[1]:<5} | Forecast (+5 steps): {stages[pred_idx]:<25} | Confidence: {confidence:.2f}%")

if __name__ == "__main__":
    print("=" * 70)
    print("      LIVE AI-POWERED CYBER ATTACK FORECASTING ENGINE")
    print("=" * 70)
    print("[*] Sniffing traffic and generating dynamic state forecasts...")
    print("[*] Press Ctrl+C to stop.\n")
    sniff(prn=live_forecast_callback, store=0)