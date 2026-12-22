import sys
import re
from datasets import load_from_disk
import numpy as np

# Increase print limits
np.set_printoptions(threshold=sys.maxsize)

VENDORS = ["MikroTik", "Cisco", "Juniper", "Arista", "Huawei", "Nokia", "Fortinet", "Palo Alto", "F5", "Vyos", "VyOS", "Mikrotik", "RouterOS"]
PROTOCOLS = ["OSPF", "BGP", "VLAN", "DHCP", "DNS", "TCP", "UDP", "HTTP", "HTTPS", "SSH", "SNMP", "NTP", "RIP", "EIGRP", "MPLS", "ISIS", "IS-IS", "GRE", "IPSec", "IPSEC", "ARP", "ICMP", "STP", "RSTP", "LACP", "FTP", "TFTP", "RADIUS", "TACACS"]
NET_CONCEPTS = ["routing", "firewall", "NAT", "interface", "IP address", "subnet", "gateway", "ACL", "access-list", "prefix", "route-map", "neighbor", "loopback", "bridge", "tunnel", "QoS", "bandwidth", "CIDR", "mask", "netmask", "broadcast", "multicast", "unicast", "default route", "static route", "dynamic route", "network address", "port", "switch", "router"]

DATASETS = {
    "ConfigGeneration": r"c:\Users\MyBook Hype AMD\OneDrive\Documents\llm project\datasets\NetConfEval_ConfigGeneration",
    "FormalSpecTranslation": r"c:\Users\MyBook Hype AMD\OneDrive\Documents\llm project\datasets\NetConfEval_FormalSpecTranslation",
    "RoutingCodeGeneration": r"c:\Users\MyBook Hype AMD\OneDrive\Documents\llm project\datasets\NetConfEval_RoutingCodeGeneration",
}

def count_keyword_occurrences(texts, keywords):
    """Count occurrences of keywords across all texts (case-insensitive)."""
    results = {}
    for kw in keywords:
        count = 0
        for t in texts:
            if t is None:
                continue
            count += len(re.findall(re.escape(kw), str(t), re.IGNORECASE))
        if count > 0:
            results[kw] = count
    return results

def analyze_dataset(name, path):
    sep = "=" * 100
    print(f"\n{sep}")
    print(f"  DATASET: {name}")
    print(f"  Path: {path}")
    print(sep)

    ds = load_from_disk(path)
    print(f"\nDataset object type: {type(ds)}")
    print(f"Dataset info: {ds}")

    # Handle DatasetDict vs Dataset
    from datasets import DatasetDict
    if isinstance(ds, DatasetDict):
        split_names = list(ds.keys())
        print(f"Splits available: {split_names}")
        ds = ds[split_names[0]]
        print(f"Using split: '{split_names[0]}' with {len(ds)} rows")

    # Convert to pandas
    df = ds.to_pandas()

    # 1. Total rows
    print(f"\n--- 1. Total Rows ---")
    print(f"Total rows: {len(df)}")
    print(f"Total columns: {len(df.columns)}")

    # 2. Column names and types
    print(f"\n--- 2. Column Names and Types ---")
    for col in df.columns:
        print(f"  {col}: {df[col].dtype}")

    # 3. Missing values
    print(f"\n--- 3. Missing Values Per Column ---")
    missing = df.isnull().sum()
    for col in df.columns:
        print(f"  {col}: {missing[col]} missing ({missing[col]/len(df)*100:.2f}%)")

    # Classify columns
    text_cols = []
    numeric_cols = []
    bool_cols = []
    other_cols = []

    for col in df.columns:
        if df[col].dtype == bool or (df[col].dtype == object and df[col].dropna().apply(lambda x: isinstance(x, bool)).all()):
            bool_cols.append(col)
        elif df[col].dtype == object or df[col].dtype.name == 'string':
            # Check if it's actually string data
            sample = df[col].dropna().head(5)
            if len(sample) > 0 and all(isinstance(v, str) for v in sample):
                text_cols.append(col)
            else:
                other_cols.append(col)
        elif np.issubdtype(df[col].dtype, np.number):
            numeric_cols.append(col)
        elif df[col].dtype == 'bool':
            bool_cols.append(col)
        else:
            other_cols.append(col)

    print(f"\nColumn classification:")
    print(f"  Text columns: {text_cols}")
    print(f"  Numeric columns: {numeric_cols}")
    print(f"  Boolean columns: {bool_cols}")
    print(f"  Other columns: {other_cols}")

    # 4. Text/String columns
    print(f"\n--- 4. Text/String Column Analysis ---")
    for col in text_cols:
        print(f"\n  Column: '{col}'")
        non_null = df[col].dropna()
        if len(non_null) == 0:
            print(f"    All values are null.")
            continue
        lengths = non_null.astype(str).str.len()
        print(f"    Non-null count: {len(non_null)}")
        print(f"    Min length: {lengths.min()}")
        print(f"    Max length: {lengths.max()}")
        print(f"    Mean length: {lengths.mean():.2f}")
        print(f"    Median length: {lengths.median():.2f}")
        print(f"    Unique values: {non_null.nunique()}")

        # 3 representative examples
        n_examples = min(3, len(non_null))
        indices = np.linspace(0, len(non_null) - 1, n_examples, dtype=int)
        for i, idx in enumerate(indices):
            val = str(non_null.iloc[idx])
            print(f"\n    --- Example {i+1} (row index {non_null.index[idx]}, length={len(val)}) ---")
            print(val[:1000])
            if len(val) > 1000:
                print(f"    ... [TRUNCATED, total length: {len(val)}]")

    # 5. Numeric columns
    print(f"\n--- 5. Numeric Column Analysis ---")
    for col in numeric_cols:
        print(f"\n  Column: '{col}'")
        non_null = df[col].dropna()
        if len(non_null) == 0:
            print(f"    All values are null.")
            continue
        print(f"    Non-null count: {len(non_null)}")
        print(f"    Min: {non_null.min()}")
        print(f"    Max: {non_null.max()}")
        print(f"    Mean: {non_null.mean():.4f}")
        print(f"    Median: {non_null.median():.4f}")
        print(f"    Std: {non_null.std():.4f}")
        nunique = non_null.nunique()
        print(f"    Unique values: {nunique}")
        if nunique <= 30:
            print(f"    Value counts:")
            vc = non_null.value_counts().sort_index()
            for v, c in vc.items():
                print(f"      {v}: {c}")

    # 6. Boolean columns
    print(f"\n--- 6. Boolean Column Analysis ---")
    if not bool_cols:
        print("  No boolean columns found.")
    for col in bool_cols:
        print(f"\n  Column: '{col}'")
        vc = df[col].value_counts(dropna=False)
        for v, c in vc.items():
            print(f"    {v}: {c}")

    # 7. Vendor mentions
    print(f"\n--- 7. Vendor Mentions ---")
    all_text = []
    for col in text_cols:
        all_text.extend(df[col].dropna().astype(str).tolist())
    vendor_counts = count_keyword_occurrences(all_text, VENDORS)
    if vendor_counts:
        for k, v in sorted(vendor_counts.items(), key=lambda x: -x[1]):
            print(f"  {k}: {v} occurrences")
    else:
        print("  No vendor mentions found.")

    # 8. Protocol mentions
    print(f"\n--- 8. Protocol Mentions ---")
    proto_counts = count_keyword_occurrences(all_text, PROTOCOLS)
    if proto_counts:
        for k, v in sorted(proto_counts.items(), key=lambda x: -x[1]):
            print(f"  {k}: {v} occurrences")
    else:
        print("  No protocol mentions found.")

    # 9. Networking concept mentions
    print(f"\n--- 9. Networking Concept Mentions ---")
    net_counts = count_keyword_occurrences(all_text, NET_CONCEPTS)
    if net_counts:
        for k, v in sorted(net_counts.items(), key=lambda x: -x[1]):
            print(f"  {k}: {v} occurrences")
    else:
        print("  No networking concept mentions found.")

    # 10. Configuration vs abstract/formal check
    print(f"\n--- 10. Configuration vs Abstract/Formal Specification ---")
    config_indicators = ["interface ", "ip address ", "router ", "set ", "no ", "enable", "hostname ", "access-list", "!", "configure terminal", "/ip ", "/interface ", "/routing "]
    formal_indicators = ["forall", "exists", "assert", "constraint", "specification", "predicate", "invariant", "⊆", "∀", "∃", "⇒", "∧", "∨", "¬"]
    
    config_count = 0
    formal_count = 0
    for t in all_text:
        t_lower = t.lower()
        for ci in config_indicators:
            if ci.lower() in t_lower:
                config_count += 1
                break
        for fi in formal_indicators:
            if fi.lower() in t_lower:
                formal_count += 1
                break
    
    print(f"  Texts matching device configuration patterns: {config_count}")
    print(f"  Texts matching formal/abstract specification patterns: {formal_count}")
    if config_count > formal_count:
        print(f"  => Likely contains actual device configurations")
    elif formal_count > config_count:
        print(f"  => Likely contains abstract/formal specifications")
    else:
        print(f"  => Mixed or indeterminate")

    # 11. Full row prints
    print(f"\n--- 11. Full Row Content ---")
    return df

def print_full_rows(df, name, row_indices, label=""):
    for idx in row_indices:
        if idx >= len(df):
            continue
        print(f"\n{'~'*80}")
        print(f"  {name} - Row {idx} {label}")
        print(f"{'~'*80}")
        row = df.iloc[idx]
        for col in df.columns:
            val = str(row[col])
            print(f"\n  [{col}] (length={len(val)}):")
            print(val)

# ==========================================
# MAIN EXECUTION
# ==========================================
print("=" * 100)
print("  COMPREHENSIVE EDA FOR ALL THREE NetConfEval DATASETS")
print("=" * 100)

# --- ConfigGeneration ---
df_cg = analyze_dataset("ConfigGeneration", DATASETS["ConfigGeneration"])
print(f"\nConfigGeneration has {len(df_cg)} rows. Printing ALL rows:")
print_full_rows(df_cg, "ConfigGeneration", list(range(len(df_cg))))

# --- RoutingCodeGeneration ---
df_rcg = analyze_dataset("RoutingCodeGeneration", DATASETS["RoutingCodeGeneration"])
print(f"\nRoutingCodeGeneration has {len(df_rcg)} rows. Printing ALL rows:")
print_full_rows(df_rcg, "RoutingCodeGeneration", list(range(len(df_rcg))))

# --- FormalSpecTranslation ---
df_fst = analyze_dataset("FormalSpecTranslation", DATASETS["FormalSpecTranslation"])
print(f"\nFormalSpecTranslation has {len(df_fst)} rows. Printing first 5 and last 5 rows:")
print_full_rows(df_fst, "FormalSpecTranslation", list(range(min(5, len(df_fst)))), label="(first 5)")
if len(df_fst) > 5:
    print_full_rows(df_fst, "FormalSpecTranslation", list(range(max(0, len(df_fst)-5), len(df_fst))), label="(last 5)")

# Additional: value_counts for all categorical/discrete columns in FormalSpecTranslation
print(f"\n{'='*100}")
print(f"  FormalSpecTranslation - Value Counts for Categorical/Discrete Columns")
print(f"{'='*100}")
for col in df_fst.columns:
    nunique = df_fst[col].nunique()
    if nunique <= 50 or df_fst[col].dtype == object:
        if df_fst[col].dtype == object:
            # Only show value_counts if reasonably discrete
            if nunique <= 100:
                print(f"\n  Column: '{col}' (unique={nunique})")
                vc = df_fst[col].value_counts(dropna=False)
                for v, c in vc.items():
                    val_str = str(v)
                    if len(val_str) > 200:
                        val_str = val_str[:200] + "..."
                    print(f"    {val_str}: {c}")
            else:
                print(f"\n  Column: '{col}' (unique={nunique}) - too many unique values for value_counts, showing top 20")
                vc = df_fst[col].value_counts(dropna=False).head(20)
                for v, c in vc.items():
                    val_str = str(v)
                    if len(val_str) > 200:
                        val_str = val_str[:200] + "..."
                    print(f"    {val_str}: {c}")
        else:
            print(f"\n  Column: '{col}' (unique={nunique})")
            vc = df_fst[col].value_counts(dropna=False).sort_index()
            for v, c in vc.items():
                print(f"    {v}: {c}")

print(f"\n{'='*100}")
print("  EDA COMPLETE")
print(f"{'='*100}")
