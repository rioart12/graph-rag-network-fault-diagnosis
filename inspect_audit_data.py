import json
import pandas as pd
import re

# Load files
with open('processed/pilot_fault_dataset_v01.jsonl', 'r', encoding='utf-8') as f:
    cases = [json.loads(line) for line in f]

with open('processed/pilot_causal_graph.jsonl', 'r', encoding='utf-8') as f:
    graphs = [json.loads(line) for line in f]

print(f"Loaded {len(cases)} cases and {len(graphs)} graphs.")

# Check fields in first case
print("\nSample Case Fields:", list(cases[0].keys()))
print("Sample Graph Fields:", list(graphs[0].keys()))
