from scapy.all import IP, TCP, wrpcap

packets = []
# Generate 100 sample packets
for port in range(20, 120):
    pkt = IP(src="192.168.1.50", dst="192.168.1.1") / TCP(dport=port, flags="S")
    packets.append(pkt)

# Write to a valid PCAP file
wrpcap("sample_traffic.pcap", packets)
print("[+] Created 'sample_traffic.pcap' in your project folder successfully!")