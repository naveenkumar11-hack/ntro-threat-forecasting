import webview
import subprocess
import time
import sys

# 1. Start Streamlit in headless background mode
proc = subprocess.Popen([
    sys.executable, "-m", "streamlit", "run", "dashboard.py",
    "--server.headless=true",
    "--server.port=8501"
])

time.sleep(3)  # Allow the backend server to initialize

# 2. Launch Native Desktop Window
window = webview.create_window(
    title="NTRO Cyber Threat Forecaster Suite",
    url="http://localhost:8501",
    width=1280,
    height=800,
    resizable=True
)

webview.start()

# Terminate background server on window close
proc.terminate()