import pandas as pd
import re

df = pd.read_csv('processed/mikrotik_clean_v01.csv')

def extract_clean_script(content_str):
    if not isinstance(content_str, str):
        return ""
    # If wrapped in html code tag, extract inner code
    if "<code" in content_str and "</code>" in content_str:
        m = re.search(r"<code[^>]*>(.*?)</code>", content_str, re.DOTALL)
        if m:
            content_str = m.group(1)
    return content_str.strip()

df['clean_script'] = df['file_content'].apply(extract_clean_script)

# Check specific patterns
p_ip = re.compile(r"(/ip\s+address\s+add|add\s+address=[\d\.\/]+.*interface=|address=[\d\.\/]+)", re.IGNORECASE)
p_route = re.compile(r"(/ip\s+route\s+add|gateway=[\d\.\w]+|dst-address=[\d\.\/]+)", re.IGNORECASE)
p_fw = re.compile(r"(/ip\s+firewall\s+filter|/ip\s+firewall\s+mangle|/ip\s+firewall\s+raw|chain=(input|forward|output)|action=(drop|accept|reject|jump))", re.IGNORECASE)
p_nat = re.compile(r"(/ip\s+firewall\s+nat|action=(masquerade|dst-nat|src-nat|redirect)|chain=(srcnat|dstnat))", re.IGNORECASE)
p_dhcp = re.compile(r"(/ip\s+dhcp-server|/ip\s+dhcp-client|/ip\s+pool|dhcp-server|add-default-route=)", re.IGNORECASE)
p_dns = re.compile(r"(/ip\s+dns|servers=[\d\.]+|allow-remote-requests=|/ip\s+dns\s+static)", re.IGNORECASE)
p_bridge = re.compile(r"(/interface\s+bridge|bridge=|bridge\s+add|/interface\s+bridge\s+port)", re.IGNORECASE)
p_vpn = re.compile(r"(/interface\s+ovpn|/interface\s+wireguard|/interface\s+gre|/ppp\s+secret|/interface\s+eoip)", re.IGNORECASE)

df['IP_fault_eligible'] = df['clean_script'].apply(lambda x: bool(p_ip.search(x)))
df['routing_fault_eligible'] = df['clean_script'].apply(lambda x: bool(p_route.search(x)))
df['firewall_fault_eligible'] = df['clean_script'].apply(lambda x: bool(p_fw.search(x)))
df['NAT_fault_eligible'] = df['clean_script'].apply(lambda x: bool(p_nat.search(x)))
df['DHCP_fault_eligible'] = df['clean_script'].apply(lambda x: bool(p_dhcp.search(x)))
df['DNS_fault_eligible'] = df['clean_script'].apply(lambda x: bool(p_dns.search(x)))
df['bridge_fault_eligible'] = df['clean_script'].apply(lambda x: bool(p_bridge.search(x)))
df['VPN_fault_eligible'] = df['clean_script'].apply(lambda x: bool(p_vpn.search(x)))

eligibility_cols = [
    'IP_fault_eligible', 'routing_fault_eligible', 'firewall_fault_eligible',
    'NAT_fault_eligible', 'DHCP_fault_eligible', 'DNS_fault_eligible',
    'bridge_fault_eligible', 'VPN_fault_eligible'
]

print("=== ELIGIBILITY COUNTS (out of 340 clean rows) ===")
print(df[eligibility_cols].sum())
print("\n=== ROWS WITH AT LEAST 1 ELIGIBLE CATEGORY ===")
any_eligible = df[eligibility_cols].any(axis=1)
print(f"Total eligible configs: {any_eligible.sum()} out of {len(df)}")
