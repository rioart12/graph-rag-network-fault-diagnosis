"""
Comprehensive EDA for MikroTik GitHub Repos dataset.
Uses datasets.load_from_disk() to load, then computes 24 analysis sections.
"""

import ast
import sys
from collections import Counter

import numpy as np
import pandas as pd
from datasets import load_from_disk

pd.set_option("display.max_columns", None)
pd.set_option("display.max_rows", 200)
pd.set_option("display.width", 200)
pd.set_option("display.max_colwidth", 300)

DATASET_PATH = r"c:\Users\MyBook Hype AMD\OneDrive\Documents\llm project\datasets\mikrotik_github_repos"

print("=" * 80)
print("LOADING DATASET")
print("=" * 80)
ds = load_from_disk(DATASET_PATH)
print(f"Dataset object: {ds}")
# It's a DatasetDict; get the train split
if hasattr(ds, "keys"):
    split_name = list(ds.keys())[0]
    print(f"Using split: '{split_name}'")
    ds = ds[split_name]

df = ds.to_pandas()
print(f"Converted to pandas DataFrame: {df.shape}")
print(f"Columns: {list(df.columns)}")
print(f"Dtypes:\n{df.dtypes}")
print()

# ============================================================
# 1. Total rows and valid/non-empty records
# ============================================================
print("=" * 80)
print("1. TOTAL ROWS AND VALID/NON-EMPTY RECORDS")
print("=" * 80)
total_rows = len(df)
valid_rows = df["file_content"].apply(lambda x: x is not None and str(x).strip() != "").sum()
print(f"Total rows: {total_rows}")
print(f"Valid (non-empty file_content) rows: {valid_rows}")
print(f"Empty/null file_content rows: {total_rows - valid_rows}")
print()

# ============================================================
# 2. Exact duplicate rows (all columns identical)
# ============================================================
print("=" * 80)
print("2. EXACT DUPLICATE ROWS (ALL COLUMNS IDENTICAL)")
print("=" * 80)
exact_dupes = df.duplicated().sum()
print(f"Exact duplicate rows: {exact_dupes}")
print(f"Percentage: {exact_dupes / total_rows * 100:.4f}%")
print()

# ============================================================
# 3. Duplicate file_content values
# ============================================================
print("=" * 80)
print("3. DUPLICATE file_content VALUES (same content, different rows)")
print("=" * 80)
content_dupes = df["file_content"].duplicated().sum()
print(f"Rows with duplicate file_content: {content_dupes}")
print(f"Percentage: {content_dupes / total_rows * 100:.4f}%")
unique_contents = df["file_content"].nunique()
print(f"Unique file_content values: {unique_contents}")
print(f"Total rows: {total_rows}")
# Show top 10 most repeated file_content (by count)
content_counts = df["file_content"].value_counts()
top_repeated = content_counts[content_counts > 1].head(10)
print(f"\nTop 10 most repeated file_content (count > 1):")
for i, (content, count) in enumerate(top_repeated.items()):
    preview = repr(content[:150]) if content else repr(content)
    print(f"  [{i+1}] Count={count} | Preview: {preview}")
print()

# ============================================================
# 4. Missing values per column
# ============================================================
print("=" * 80)
print("4. MISSING VALUES PER COLUMN")
print("=" * 80)
missing = df.isnull().sum()
missing_pct = (df.isnull().sum() / total_rows * 100).round(4)
missing_df = pd.DataFrame({"missing_count": missing, "missing_pct": missing_pct})
print(missing_df.to_string())
print()

# ============================================================
# 5. Distribution of extension (top 30)
# ============================================================
print("=" * 80)
print("5. DISTRIBUTION OF `extension` (top 30)")
print("=" * 80)
ext_counts = df["extension"].value_counts(dropna=False).head(30)
print(ext_counts.to_string())
print(f"\nTotal unique extensions: {df['extension'].nunique()}")
print()

# ============================================================
# 6. Distribution of config_type
# ============================================================
print("=" * 80)
print("6. DISTRIBUTION OF `config_type`")
print("=" * 80)
ct_counts = df["config_type"].value_counts(dropna=False)
print(ct_counts.to_string())
print()

# ============================================================
# 7. Distribution of is_config
# ============================================================
print("=" * 80)
print("7. DISTRIBUTION OF `is_config`")
print("=" * 80)
print(df["is_config"].value_counts(dropna=False).to_string())
print()

# ============================================================
# 8. Distribution of is_source
# ============================================================
print("=" * 80)
print("8. DISTRIBUTION OF `is_source`")
print("=" * 80)
print(df["is_source"].value_counts(dropna=False).to_string())
print()

# ============================================================
# 9. Distribution of is_documentation
# ============================================================
print("=" * 80)
print("9. DISTRIBUTION OF `is_documentation`")
print("=" * 80)
print(df["is_documentation"].value_counts(dropna=False).to_string())
print()

# ============================================================
# 10. Distribution of has_networking
# ============================================================
print("=" * 80)
print("10. DISTRIBUTION OF `has_networking`")
print("=" * 80)
print(df["has_networking"].value_counts(dropna=False).to_string())
print()

# ============================================================
# 11. Distribution of has_automation
# ============================================================
print("=" * 80)
print("11. DISTRIBUTION OF `has_automation`")
print("=" * 80)
print(df["has_automation"].value_counts(dropna=False).to_string())
print()

# ============================================================
# 12. Distribution of has_security
# ============================================================
print("=" * 80)
print("12. DISTRIBUTION OF `has_security`")
print("=" * 80)
print(df["has_security"].value_counts(dropna=False).to_string())
print()

# ============================================================
# 13. Distribution of line_count
# ============================================================
print("=" * 80)
print("13. DISTRIBUTION OF `line_count`")
print("=" * 80)
lc = df["line_count"]
print(f"Min: {lc.min()}")
print(f"Max: {lc.max()}")
print(f"Mean: {lc.mean():.4f}")
print(f"Median: {lc.median():.4f}")
print(f"Std: {lc.std():.4f}")
for p in [25, 50, 75, 90, 95, 99]:
    print(f"  P{p}: {np.percentile(lc.dropna(), p):.2f}")
print()

# ============================================================
# 14. Distribution of content_length
# ============================================================
print("=" * 80)
print("14. DISTRIBUTION OF `content_length`")
print("=" * 80)
cl = df["content_length"]
print(f"Min: {cl.min()}")
print(f"Max: {cl.max()}")
print(f"Mean: {cl.mean():.4f}")
print(f"Median: {cl.median():.4f}")
print(f"Std: {cl.std():.4f}")
for p in [25, 50, 75, 90, 95, 99]:
    print(f"  P{p}: {np.percentile(cl.dropna(), p):.2f}")
print()

# ============================================================
# 15. Most common commands_used (top 30)
# ============================================================
print("=" * 80)
print("15. MOST COMMON `commands_used` (top 30)")
print("=" * 80)
cmd_counter = Counter()
for val in df["commands_used"].dropna():
    val = str(val).strip()
    if not val or val.lower() == "nan":
        continue
    try:
        items = ast.literal_eval(val)
        if isinstance(items, (list, tuple)):
            cmd_counter.update(items)
        else:
            cmd_counter[str(items)] += 1
    except (ValueError, SyntaxError):
        # Try comma-separated
        for item in val.split(","):
            item = item.strip().strip("[]'\"")
            if item:
                cmd_counter[item] += 1

print(f"Total unique commands: {len(cmd_counter)}")
for cmd, count in cmd_counter.most_common(30):
    print(f"  {cmd}: {count}")
print()

# ============================================================
# 16. Most common code_patterns (top 30)
# ============================================================
print("=" * 80)
print("16. MOST COMMON `code_patterns` (top 30)")
print("=" * 80)
pat_counter = Counter()
for val in df["code_patterns"].dropna():
    val = str(val).strip()
    if not val or val.lower() == "nan":
        continue
    try:
        items = ast.literal_eval(val)
        if isinstance(items, (list, tuple)):
            pat_counter.update(items)
        else:
            pat_counter[str(items)] += 1
    except (ValueError, SyntaxError):
        for item in val.split(","):
            item = item.strip().strip("[]'\"")
            if item:
                pat_counter[item] += 1

print(f"Total unique code_patterns: {len(pat_counter)}")
for pat, count in pat_counter.most_common(30):
    print(f"  {pat}: {count}")
print()

# ============================================================
# 17. Percentage of is_config=True AND has_networking=True
# ============================================================
print("=" * 80)
print("17. PERCENTAGE: is_config=True AND has_networking=True")
print("=" * 80)
useful_mask = (df["is_config"] == True) & (df["has_networking"] == True)
useful_count = useful_mask.sum()
print(f"Count: {useful_count}")
print(f"Percentage of total: {useful_count / total_rows * 100:.4f}%")
print()

# ============================================================
# 18. 5 examples: is_config=True AND has_networking=True
# ============================================================
print("=" * 80)
print("18. EXAMPLES: is_config=True AND has_networking=True (5 rows)")
print("=" * 80)
useful_df = df[useful_mask]
sample_size = min(5, len(useful_df))
if sample_size > 0:
    sample = useful_df.head(sample_size)
    for idx, (_, row) in enumerate(sample.iterrows()):
        print(f"\n--- Example {idx+1} ---")
        print(f"  repo_name: {row['repo_name']}")
        print(f"  filename: {row['filename']}")
        print(f"  extension: {row['extension']}")
        print(f"  config_type: {row['config_type']}")
        print(f"  line_count: {row['line_count']}")
        print(f"  content_length: {row['content_length']}")
        content_preview = str(row["file_content"])[:500] if row["file_content"] else ""
        print(f"  file_content (first 500 chars):\n{content_preview}")
else:
    print("No records found matching criteria.")
print()

# ============================================================
# 19. 5 examples: is_config=False AND is_documentation=False AND is_source=False
# ============================================================
print("=" * 80)
print("19. EXAMPLES: is_config=False AND is_documentation=False AND is_source=False (5 rows)")
print("=" * 80)
irrelevant_mask = (df["is_config"] == False) & (df["is_documentation"] == False) & (df["is_source"] == False)
irrelevant_df = df[irrelevant_mask]
sample_size = min(5, len(irrelevant_df))
print(f"Total irrelevant rows: {irrelevant_mask.sum()}")
if sample_size > 0:
    sample = irrelevant_df.head(sample_size)
    for idx, (_, row) in enumerate(sample.iterrows()):
        print(f"\n--- Example {idx+1} ---")
        print(f"  repo_name: {row['repo_name']}")
        print(f"  filename: {row['filename']}")
        print(f"  extension: {row['extension']}")
        content_preview = str(row["file_content"])[:300] if row["file_content"] else ""
        print(f"  file_content (first 300 chars):\n{content_preview}")
else:
    print("No records found matching criteria.")
print()

# ============================================================
# 20. Near-duplicate detection: is_config=True, file_content appearing 3+ times
# ============================================================
print("=" * 80)
print("20. NEAR-DUPLICATE DETECTION: is_config=True, file_content appearing 3+ times")
print("=" * 80)
config_df = df[df["is_config"] == True]
config_content_counts = config_df["file_content"].value_counts()
near_dupes = config_content_counts[config_content_counts >= 3]
print(f"Groups of file_content appearing 3+ times among is_config=True: {len(near_dupes)}")
print(f"Total rows involved: {near_dupes.sum()}")
print(f"\nTop 5 most duplicated contents:")
for i, (content, count) in enumerate(near_dupes.head(5).items()):
    preview = repr(str(content)[:200]) if content else repr(content)
    print(f"  [{i+1}] Count={count} | Preview: {preview}")
print()

# ============================================================
# 21. Cross-tab of config_type vs extension (top 10 each)
# ============================================================
print("=" * 80)
print("21. CROSS-TAB: config_type vs extension (top 10 each)")
print("=" * 80)
top_config_types = df["config_type"].value_counts().head(10).index.tolist()
top_extensions = df["extension"].value_counts().head(10).index.tolist()
subset = df[df["config_type"].isin(top_config_types) & df["extension"].isin(top_extensions)]
ct = pd.crosstab(subset["config_type"], subset["extension"])
print(ct.to_string())
print()

# ============================================================
# 22. Cross-tab of is_config vs has_networking
# ============================================================
print("=" * 80)
print("22. CROSS-TAB: is_config vs has_networking")
print("=" * 80)
ct2 = pd.crosstab(df["is_config"], df["has_networking"], margins=True)
print(ct2.to_string())
print()

# ============================================================
# 23. Records where content_length < 10
# ============================================================
print("=" * 80)
print("23. RECORDS WHERE content_length < 10 (likely empty/trivial)")
print("=" * 80)
short_mask = df["content_length"] < 10
short_count = short_mask.sum()
print(f"Count: {short_count}")
print(f"Percentage: {short_count / total_rows * 100:.4f}%")
if short_count > 0:
    print(f"\nExtension distribution of short records:")
    print(df[short_mask]["extension"].value_counts().head(20).to_string())
    print(f"\nSample (up to 10 rows):")
    sample = df[short_mask].head(10)[["repo_name", "filename", "extension", "content_length", "line_count"]]
    print(sample.to_string())
print()

# ============================================================
# 24. Records where line_count == 0 or content_length == 0
# ============================================================
print("=" * 80)
print("24. RECORDS WHERE line_count == 0 OR content_length == 0")
print("=" * 80)
zero_lc = (df["line_count"] == 0).sum()
zero_cl = (df["content_length"] == 0).sum()
both_zero = ((df["line_count"] == 0) & (df["content_length"] == 0)).sum()
print(f"line_count == 0: {zero_lc}")
print(f"content_length == 0: {zero_cl}")
print(f"Both zero: {both_zero}")
if zero_cl > 0:
    print(f"\nSample of content_length == 0 (up to 10):")
    sample = df[df["content_length"] == 0].head(10)[["repo_name", "filename", "extension", "content_length", "line_count"]]
    print(sample.to_string())
print()

print("=" * 80)
print("EDA COMPLETE")
print("=" * 80)
