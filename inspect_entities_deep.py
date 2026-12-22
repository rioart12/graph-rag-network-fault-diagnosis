import pandas as pd

df = pd.read_csv('processed/mikrotik_clean_v01.csv')

def show_samples(col, n=3):
    sub = df[df[col] == True]
    print(f"\n==================== ENTITY: {col} ({len(sub)} rows) ====================")
    for idx, row in sub.head(n).iterrows():
        print(f"\n--- ID: {row['record_id']} | Repo: {row['repo_name']} | File: {row['filename']} ---")
        lines = str(row['file_content']).split('\n')
        print("\n".join(lines[:10]))
        if len(lines) > 10:
            print(f"... ({len(lines)-10} more lines)")

for c in ['has_ip_address', 'has_route', 'has_gateway', 'has_firewall', 'has_nat', 'has_dhcp', 'has_dns', 'has_bridge', 'has_vpn']:
    show_samples(c, 2)
