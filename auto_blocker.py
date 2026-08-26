import subprocess
import os

class DynamicFirewall:
    def __init__(self):
        self.blocked_ips = set()

    def block_ip(self, ip_address):
        if ip_address in self.blocked_ips or ip_address in ["127.0.0.1", "localhost", "0.0.0.0"]:
            return False

        rule_name = f"NTRO_AI_BLOCK_{ip_address}"
        cmd = f'netsh advfirewall firewall add rule name="{rule_name}" dir=in action=block remoteip={ip_address}'
        
        try:
            subprocess.run(cmd, shell=True, check=True, stdout=subprocess.DEVNULL)
            self.blocked_ips.add(ip_address)
            print(f"\n[🚨 ACTIVE DEFENSE] AUTOMATICALLY BLOCKED THREAT IP: {ip_address}")
            return True
        except Exception as e:
            print(f"[-] Firewall rule injection error: {e}")
            return False

    def list_blocked(self):
        return list(self.blocked_ips)