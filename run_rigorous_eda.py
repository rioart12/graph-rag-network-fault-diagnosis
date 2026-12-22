import os
import json
import collections
import pandas as pd
import numpy as np
from datasets import load_from_disk

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATASETS_DIR = os.path.join(BASE_DIR, "datasets")
OUTPUT_DIR = os.path.join(BASE_DIR, "eda_results")
os.makedirs(OUTPUT_DIR, exist_ok=True)

print("Starting Rigorous EDA...")

# ==========================================
# 1. MIKROTIK DATASET EDA
# ==========================================
print("\n" + "="*50)
print("1. ANALYZING MIKROTIK DATASET")
print("="*50)

mikrotik_path = os.path.join(DATASETS_DIR, "mikrotik_github_repos")
ds_mikrotik = load_from_disk(mikrotik_path)
df_mt = ds_mikrotik['train'].to_pandas()

eda_mt = {}
eda_mt["total_rows"] = len(df_mt)
eda_mt["columns"] = list(df_mt.columns)

# 1. Valid / non-empty records
eda_mt["non_empty_content_count"] = int((df_mt['file_content'].str.strip() != "").sum())
eda_mt["null_content_count"] = int(df_mt['file_content'].isnull().sum())
eda_mt["empty_or_whitespace_count"] = int((df_mt['file_content'].str.strip() == "").sum())

# 2. Exact duplicate rows
eda_mt["exact_duplicate_rows"] = int(df_mt.duplicated().sum())

# 3. Duplicate file_content
eda_mt["unique_file_content_count"] = int(df_mt['file_content'].nunique())
eda_mt["duplicate_file_content_count"] = int(df_mt.duplicated(subset=['file_content']).sum())

# 4. Missing values per column
missing_per_col = df_mt.isnull().sum().to_dict()
missing_pct = (df_mt.isnull().mean() * 100).round(3).to_dict()
eda_mt["missing_values"] = {col: {"count": int(missing_per_col[col]), "pct": float(missing_pct[col])} for col in df_mt.columns}

# 5. Distribution of extension (top 30)
eda_mt["extension_distribution"] = df_mt['extension'].value_counts(dropna=False).head(30).to_dict()

# 6. Distribution of config_type
eda_mt["config_type_distribution"] = df_mt['config_type'].value_counts(dropna=False).to_dict()

# 7-12. Boolean distributions
bool_cols = ['is_config', 'is_source', 'is_documentation', 'has_networking', 'has_automation', 'has_security']
for col in bool_cols:
    if col in df_mt.columns:
        eda_mt[f"{col}_distribution"] = df_mt[col].value_counts(dropna=False).to_dict()

# 13. Line count distribution
eda_mt["line_count_stats"] = {
    "min": float(df_mt['line_count'].min()),
    "max": float(df_mt['line_count'].max()),
    "mean": float(df_mt['line_count'].mean()),
    "median": float(df_mt['line_count'].median()),
    "p25": float(np.percentile(df_mt['line_count'].dropna(), 25)),
    "p50": float(np.percentile(df_mt['line_count'].dropna(), 50)),
    "p75": float(np.percentile(df_mt['line_count'].dropna(), 75)),
    "p90": float(np.percentile(df_mt['line_count'].dropna(), 90)),
    "p95": float(np.percentile(df_mt['line_count'].dropna(), 95)),
    "p99": float(np.percentile(df_mt['line_count'].dropna(), 99)),
    "zeros": int((df_mt['line_count'] == 0).sum())
}

# 14. Content length distribution
eda_mt["content_length_stats"] = {
    "min": float(df_mt['content_length'].min()),
    "max": float(df_mt['content_length'].max()),
    "mean": float(df_mt['content_length'].mean()),
    "median": float(df_mt['content_length'].median()),
    "p25": float(np.percentile(df_mt['content_length'].dropna(), 25)),
    "p50": float(np.percentile(df_mt['content_length'].dropna(), 50)),
    "p75": float(np.percentile(df_mt['content_length'].dropna(), 75)),
    "p90": float(np.percentile(df_mt['content_length'].dropna(), 90)),
    "p95": float(np.percentile(df_mt['content_length'].dropna(), 95)),
    "p99": float(np.percentile(df_mt['content_length'].dropna(), 99)),
    "less_than_10": int((df_mt['content_length'] < 10).sum()),
    "zeros": int((df_mt['content_length'] == 0).sum())
}

# 15. Commands used parsing
def parse_list_col(col_series):
    counter = collections.Counter()
    for item in col_series.dropna():
        if isinstance(item, list) or isinstance(item, np.ndarray):
            for x in item:
                counter[str(x)] += 1
        elif isinstance(item, str):
            item_str = item.strip()
            if item_str.startswith('[') and item_str.endswith(']'):
                try:
                    import ast
                    parsed = ast.literal_eval(item_str)
                    for x in parsed:
                        counter[str(x)] += 1
                except:
                    # fallback split
                    cleaned = item_str.strip('[]').replace("'", "").replace('"', "")
                    for x in cleaned.split(','):
                        if x.strip():
                            counter[x.strip()] += 1
            else:
                if item_str:
                    counter[item_str] += 1
    return counter

cmd_counter = parse_list_col(df_mt['commands_used'])
eda_mt["top_35_commands_used"] = dict(cmd_counter.most_common(35))

# 16. Code patterns parsing
pattern_counter = parse_list_col(df_mt['code_patterns'])
eda_mt["top_35_code_patterns"] = dict(pattern_counter.most_common(35))

# 17. Useful network configs: is_config=True AND has_networking=True
useful_configs = df_mt[(df_mt['is_config'] == True) & (df_mt['has_networking'] == True)]
eda_mt["useful_configs_count"] = len(useful_configs)
eda_mt["useful_configs_pct"] = float(round((len(useful_configs) / len(df_mt)) * 100, 2))

# 18. Cross tab config_type vs is_config & has_networking
ct_cf_net = pd.crosstab(df_mt['is_config'], df_mt['has_networking'], margins=True).to_dict()
eda_mt["crosstab_is_config_vs_has_networking"] = ct_cf_net

# Top extensions for useful configs
eda_mt["useful_configs_extensions"] = useful_configs['extension'].value_counts().head(15).to_dict()
eda_mt["useful_configs_config_types"] = useful_configs['config_type'].value_counts().to_dict()

# 19. Duplication analysis among is_config=True
config_rows = df_mt[df_mt['is_config'] == True]
config_content_counts = config_rows['file_content'].value_counts()
dups_3_plus = config_content_counts[config_content_counts >= 3]
eda_mt["config_duplicated_content_groups_3plus"] = len(dups_3_plus)
eda_mt["config_total_rows_in_3plus_dups"] = int(dups_3_plus.sum())

top_dups = []
for content_str, cnt in dups_3_plus.head(5).items():
    top_dups.append({
        "duplicate_count": int(cnt),
        "preview": content_str[:250].replace('\n', '\\n')
    })
eda_mt["top_duplicated_config_samples"] = top_dups

# Repositories distribution
eda_mt["unique_repos_count"] = int(df_mt['repo_name'].nunique())
eda_mt["top_15_repos"] = df_mt['repo_name'].value_counts().head(15).to_dict()

# 20. Representative Examples
valid_examples = []
for idx, row in useful_configs.sample(n=min(5, len(useful_configs)), random_state=42).iterrows():
    valid_examples.append({
        "repo_name": row['repo_name'],
        "filename": row['filename'],
        "extension": row['extension'],
        "config_type": row['config_type'],
        "line_count": int(row['line_count']),
        "content_length": int(row['content_length']),
        "preview": row['file_content'][:500]
    })
eda_mt["valid_config_examples"] = valid_examples

irrelevant_df = df_mt[(df_mt['is_config'] == False) & (df_mt['is_documentation'] == False) & (df_mt['is_source'] == False)]
eda_mt["irrelevant_rows_count"] = len(irrelevant_df)
irrelevant_examples = []
for idx, row in irrelevant_df.sample(n=min(5, len(irrelevant_df)), random_state=42).iterrows():
    irrelevant_examples.append({
        "repo_name": row['repo_name'],
        "filename": row['filename'],
        "extension": row['extension'],
        "config_type": row['config_type'],
        "preview": str(row['file_content'])[:300]
    })
eda_mt["irrelevant_file_examples"] = irrelevant_examples

# Save MikroTik EDA JSON
with open(os.path.join(OUTPUT_DIR, "mikrotik_eda.json"), "w", encoding="utf-8") as f:
    json.dump(eda_mt, f, indent=2, default=str)
print("MikroTik EDA Completed and saved.")


# ==========================================
# 2. NETCONFEVAL DATASETS EDA
# ==========================================
print("\n" + "="*50)
print("2. ANALYZING NETCONFEVAL DATASETS")
print("="*50)

netconf_subsets = [
    ("Configuration Generation", "NetConfEval_ConfigGeneration"),
    ("Formal Specification Translation", "NetConfEval_FormalSpecTranslation"),
    ("Routing Code Generation", "NetConfEval_RoutingCodeGeneration")
]

eda_netconf = {}

for name, folder in netconf_subsets:
    p = os.path.join(DATASETS_DIR, folder)
    ds = load_from_disk(p)
    df = ds['train'].to_pandas()
    
    subset_info = {
        "dataset_name": name,
        "folder": folder,
        "total_rows": len(df),
        "columns": list(df.columns),
        "missing_values": df.isnull().sum().to_dict()
    }
    
    # Text search keywords
    vendors = ["cisco", "mikrotik", "juniper", "arista", "huawei", "frr", "vyos", "bird", "quagga"]
    protocols = ["ospf", "bgp", "rip", "isis", "vlan", "dhcp", "dns", "nat", "acl", "firewall", "vxlan", "mpls"]
    
    vendor_hits = collections.Counter()
    protocol_hits = collections.Counter()
    
    all_text = ""
    for col in df.columns:
        if df[col].dtype == 'object':
            col_text = df[col].astype(str).str.lower().str.cat(sep=" ")
            all_text += " " + col_text
            
    for v in vendors:
        c = all_text.count(v)
        if c > 0:
            vendor_hits[v] = c
    for proto in protocols:
        c = all_text.count(proto)
        if c > 0:
            protocol_hits[proto] = c
            
    subset_info["vendor_mentions"] = dict(vendor_hits)
    subset_info["protocol_mentions"] = dict(protocol_hits)
    
    # Store complete rows for inspection
    if name == "Configuration Generation":
        subset_info["all_rows"] = df.to_dict(orient="records")
    elif name == "Routing Code Generation":
        subset_info["all_rows"] = df.to_dict(orient="records")
    elif name == "Formal Specification Translation":
        subset_info["stats"] = {
            "n_policy_types_dist": df['n_policy_types'].value_counts().to_dict() if 'n_policy_types' in df.columns else {},
            "max_n_requirements_dist": df['max_n_requirements'].value_counts().to_dict() if 'max_n_requirements' in df.columns else {},
            "iteration_dist": df['iteration'].value_counts().head(10).to_dict() if 'iteration' in df.columns else {},
            "prompt_length_stats": {
                "min": float(df['human_language'].str.len().min()),
                "max": float(df['human_language'].str.len().max()),
                "mean": float(df['human_language'].str.len().mean()),
            } if 'human_language' in df.columns else {},
            "expected_length_stats": {
                "min": float(df['expected'].str.len().min()),
                "max": float(df['expected'].str.len().max()),
                "mean": float(df['expected'].str.len().mean()),
            } if 'expected' in df.columns else {}
        }
        subset_info["head_3_rows"] = df.head(3).to_dict(orient="records")
        subset_info["tail_2_rows"] = df.tail(2).to_dict(orient="records")
        
    eda_netconf[name] = subset_info

with open(os.path.join(OUTPUT_DIR, "netconfeval_eda.json"), "w", encoding="utf-8") as f:
    json.dump(eda_netconf, f, indent=2, default=str)
print("NetConfEval EDA Completed and saved.")

# ==========================================
# 3. MIKROTIK PROTOCOL & NETWORK CONCEPT DEEP-DIVE
# ==========================================
print("\n" + "="*50)
print("3. DEEP DIVE INTO MIKROTIK NETWORKING CONCEPTS")
print("="*50)

# Check specific network domains in useful_configs
domain_keywords = {
    "ip_addressing": ["/ip address", "add address=", "address="],
    "default_gateway_or_routes": ["/ip route", "gateway=", "dst-address="],
    "dhcp_server_client": ["/ip dhcp-server", "/ip dhcp-client", "dhcp-server", "dhcp-client"],
    "dns": ["/ip dns", "servers=", "allow-remote-requests"],
    "firewall_nat_filter": ["/ip firewall filter", "/ip firewall nat", "chain=srcnat", "chain=dstnat", "action=masquerade"],
    "vlan": ["/interface vlan", "vlan-id=", "/interface bridge vlan"],
    "bridge": ["/interface bridge", "bridge="],
    "ospf": ["/routing ospf", "ospf", "instance", "area="],
    "bgp": ["/routing bgp", "bgp", "remote.as=", "as="],
    "wireless_wifi": ["/interface wireless", "/caps-man", "ssid=", "security-profile"],
    "vpn_tunnels": ["/interface wireguard", "/interface ovpn-client", "/interface l2tp-server", "/interface gre", "/ppp secret"],
    "queues_qos": ["/queue simple", "/queue tree", "max-limit="]
}

useful_cfgs_text = useful_configs['file_content'].str.lower()
domain_stats = {}
for domain, kws in domain_keywords.items():
    pattern = "|".join([k.lower() for k in kws])
    count = int(useful_cfgs_text.str.contains(pattern, regex=True).sum())
    pct = round((count / len(useful_configs)) * 100, 2)
    domain_stats[domain] = {"count": count, "pct": pct}

with open(os.path.join(OUTPUT_DIR, "mikrotik_domain_breakdown.json"), "w", encoding="utf-8") as f:
    json.dump(domain_stats, f, indent=2)

print("Domain breakdown completed.")
print("All EDA tasks finished successfully!")
