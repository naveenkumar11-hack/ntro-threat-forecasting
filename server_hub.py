import asyncio
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="NTRO Central SOC Hub")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Active connected browser dashboards and endpoint agents
browser_clients = set()
agent_connections = set()
simulated_state = {"mode": "normal"}

@app.websocket("/ws")
async def websocket_dashboard(websocket: WebSocket):
    await websocket.accept()
    browser_clients.add(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        browser_clients.remove(websocket)

@app.websocket("/ws/agent")
async def websocket_agent(websocket: WebSocket):
    await websocket.accept()
    agent_connections.add(websocket)
    try:
        while True:
            # Receive processed threat telemetry from local endpoint agents
            data = await websocket.receive_json()
            # Broadcast live telemetry directly to connected SOC dashboards
            for client in list(browser_clients):
                try:
                    await client.send_json(data)
                except Exception:
                    browser_clients.remove(client)
    except WebSocketDisconnect:
        agent_connections.remove(websocket)

@app.post("/trigger_attack")
async def trigger_attack(mode: str):
    simulated_state["mode"] = mode
    # Forward simulation mode down to active endpoint agents
    for agent in list(agent_connections):
        try:
            await agent.send_json({"command": "set_mode", "mode": mode})
        except Exception:
            pass
    return {"status": f"Simulation set to {mode}"}

@app.post("/reset_baseline")
async def reset_baseline():
    simulated_state["mode"] = "normal"
    for agent in list(agent_connections):
        try:
            await agent.send_json({"command": "set_mode", "mode": "normal"})
        except Exception:
            pass
    return {"status": "Baseline normal traffic restored"}

@app.post("/unblock_ip")
async def unblock_ip(ip: str):
    # Relay the administrative unblock command down to the host agent
    for agent in list(agent_connections):
        try:
            await agent.send_json({"command": "unblock", "ip": ip})
        except Exception:
            pass
    return {"status": f"Remote unblock directive dispatched for IP: {ip}"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)