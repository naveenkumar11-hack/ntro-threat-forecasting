import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, Dataset

# 1. SYNTHETIC TELEMETRY GENERATOR
def generate_traffic(num_samples=1200):
    np.random.seed(42)
    features, labels = [], []
    for i in range(num_samples):
        if i > 400 and i <= 800:
            state = 1  # Reconnaissance / Port Scan
            pkt_len, port, syn, ack, fin, iat = 64, np.random.randint(20, 1024), 1, 0, 0, 0.005
        elif i > 800:
            state = 2  # Active Exploitation
            pkt_len, port, syn, ack, fin, iat = np.random.normal(1200, 200), 22, 1, 1, 0, 0.02
        else:
            state = 0  # Normal Benign
            pkt_len, port, syn, ack, fin, iat = np.random.normal(500, 100), 80, 0, 1, 0, np.random.exponential(0.1)
        features.append([pkt_len, port, syn, ack, fin, iat])
        labels.append(state)
        
    feat_arr = np.array(features, dtype=np.float32)
    norm_arr = (feat_arr - feat_arr.mean(axis=0)) / (feat_arr.std(axis=0) + 1e-6)
    return norm_arr, np.array(labels, dtype=np.int64)

# 2. SEQUENCE DATASET
class SequenceDataset(Dataset):
    def __init__(self, data, labels, window=20, k=5):
        self.X, self.y = [], []
        for i in range(len(data) - window - k + 1):
            self.X.append(data[i : i + window])
            self.y.append(labels[i + window + k - 1])
        self.X = torch.tensor(np.array(self.X), dtype=torch.float32)
        self.y = torch.tensor(np.array(self.y), dtype=torch.long)
    def __len__(self): return len(self.X)
    def __getitem__(self, idx): return self.X[idx], self.y[idx]

# 3. DYNAMIC WORLD MODEL (LSTM)
class AttackForecaster(nn.Module):
    def __init__(self):
        super().__init__()
        self.lstm = nn.LSTM(input_size=6, hidden_size=64, num_layers=2, batch_first=True)
        self.fc = nn.Sequential(nn.Linear(64, 32), nn.ReLU(), nn.Linear(32, 3))
    def forward(self, x):
        out, _ = self.lstm(x)
        return self.fc(out[:, -1, :])

# 4. RUN TRAINING & SIMULATION
if __name__ == "__main__":
    print("\n[+] Training World Model on Dynamic Sequence Transitions...")
    data, labels = generate_traffic()
    dataset = SequenceDataset(data, labels)
    loader = DataLoader(dataset, batch_size=32, shuffle=True)
    
    model = AttackForecaster()
    opt = torch.optim.Adam(model.parameters(), lr=0.005)
    criterion = nn.CrossEntropyLoss()
    
    model.train()
    for epoch in range(1, 6):
        for bx, by in loader:
            opt.zero_grad()
            loss = criterion(model(bx), by)
            loss.backward()
            opt.step()
        print(f"    Epoch {epoch}/5 Complete")

    # Dynamic Simulation Inference Test
    model.eval()
    test_window = torch.tensor(data[420:440], dtype=torch.float32).unsqueeze(0)
    with torch.no_grad():
        probs = torch.softmax(model(test_window), dim=1).numpy()[0]
    
    stages = ["Normal (Benign)", "Reconnaissance (Port Scan)", "Active Exploitation"]
    print("\n" + "=" * 50)
    print("      DYNAMIC ATTACK FORECAST RESULTS")
    print("=" * 50)
    print(f"Forecast Horizon: +5 Steps Ahead")
    print(f"Predicted State : {stages[np.argmax(probs)]}")
    print(f"Confidence      : {np.max(probs)*100:.2f}%")
    print("=" * 50 + "\n")