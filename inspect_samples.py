import pandas as pd
import json

df = pd.read_csv('processed/pilot_fault_dataset_v01.csv')

# Sample 20 cases representing all categories
samples = []
for cat in df['fault_category'].unique():
    cat_df = df[df['fault_category'] == cat]
    n_sample = max(1, int(round(20 * len(cat_df) / len(df))))
    samples.append(cat_df.head(n_sample))

sample_df = pd.concat(samples).head(20).reset_index(drop=True)

print("=== 20 MANUAL VALIDATION SAMPLES ===")
for idx, row in sample_df.iterrows():
    print(f"\n[{idx+1}] CASE ID: {row['case_id']} | Split: {row['split']} | Category: {row['fault_category']} | Hops: {row['hop_count']} ({row['difficulty_level']})")
    print(f"  - Description: {row['fault_description']}")
    print(f"  - Root Cause: {row['root_cause']}")
    print(f"  - Expected Impact: {row['expected_impact']}")
    print(f"  - Solution: {row['solution']}")
    print(f"  - Causal Chain: {row['causal_chain']}")
    print(f"  - Mutation: {row['mutation']}")
    print(f"  - Validation Status: {row['validation_status']}")
