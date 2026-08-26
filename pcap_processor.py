import time
import numpy as np
from scapy.all import sniff, IP, TCP, UDP

# Shared rolling buffer of 20 packets (matches LSTM model input window)
WINDOW_SIZE = 20
packet_window = []
last_timestamp = time.time()

def extract_features(packet):
    """Extracts 6 core telemetry features from raw network packets."""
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

def process_packet(packet):
    """Callback function triggered for every live intercepted packet."""
    feat = extract_features(packet)
    if feat is None:
        return

    packet_window.append(feat)

    # Maintain fixed sliding window size
    if len(packet_window) > WINDOW_SIZE:
        packet_window.pop(0)

    # Display rolling telemetry when full window is ready
    if len(packet_window) == WINDOW_SIZE:
        latest_port = feat[1]
        latest_iat = feat[5]
        print(f"[+] Ingested Window (20 pkts) | Dst Port: {latest_port:<5} | SYN: {feat[2]} | IAT: {latest_iat:.4f}s")

if __name__ == "__main__":
    print("=" * 60)
    print("  LIVE PCAP PACKET SNIFFER & INGESTION PIPELINE")
    print("=" * 60)
    print("[*] Sniffing live traffic... Generate traffic by opening websites.")
    print("[*] Press Ctrl+C to stop.\n")

    # Sniff packets across active interfaces
    sniff(prn=process_packet, store=0)