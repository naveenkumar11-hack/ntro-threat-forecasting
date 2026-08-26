import asyncio
import json
import random
import time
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

    async def broadcast(self, data: dict):
        for connection in self.active_connections:
            try:
                await connection.send_text(json.dumps(data))
            except Exception:
                pass

manager = ConnectionManager()

# Global state to track simulation overrides
current_threat_state = {
    "mode": "benign",
    "target_port": 80,
    "source_ip": "192.168.1.105"
}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # Baseline or Attack telemetry generation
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
    return {"status": f"Attack mode set to {mode}"}

@app.post("/reset_baseline")
async def reset_baseline():
    current_threat_state["mode"] = "benign"
    return {"status": "Reset to benign traffic"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)