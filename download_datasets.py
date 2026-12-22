from datasets import load_dataset
import os

SAVE_DIR = os.path.join(os.path.dirname(__file__), "datasets")
os.makedirs(SAVE_DIR, exist_ok=True)

# --- 1. NetConfEval - Configuration Generation ---
print("=" * 60)
print("[1/4] Downloading: NetConfEval - Configuration Generation")
print("=" * 60)
ds1 = load_dataset("NetConfEval/NetConfEval", "Configuration Generation")
ds1.save_to_disk(os.path.join(SAVE_DIR, "NetConfEval_ConfigGeneration"))
print(f"  -> Saved! {ds1}\n")

# --- 2. NetConfEval - Formal Specification Translation ---
print("=" * 60)
print("[2/4] Downloading: NetConfEval - Formal Specification Translation")
print("=" * 60)
ds2 = load_dataset("NetConfEval/NetConfEval", "Formal Specification Translation")
ds2.save_to_disk(os.path.join(SAVE_DIR, "NetConfEval_FormalSpecTranslation"))
print(f"  -> Saved! {ds2}\n")

# --- 3. NetConfEval - Routing Code Generation ---
print("=" * 60)
print("[3/4] Downloading: NetConfEval - Routing Code Generation")
print("=" * 60)
ds3 = load_dataset("NetConfEval/NetConfEval", "Routing Code Generation")
ds3.save_to_disk(os.path.join(SAVE_DIR, "NetConfEval_RoutingCodeGeneration"))
print(f"  -> Saved! {ds3}\n")

# --- 4. Mikrotik GitHub Repos ---
print("=" * 60)
print("[4/4] Downloading: vivek-dodia/mikrotik-github-repos")
print("=" * 60)
ds4 = load_dataset("vivek-dodia/mikrotik-github-repos")
ds4.save_to_disk(os.path.join(SAVE_DIR, "mikrotik_github_repos"))
print(f"  -> Saved! {ds4}\n")

print("=" * 60)
print("ALL DATASETS DOWNLOADED SUCCESSFULLY!")
print(f"Saved to: {os.path.abspath(SAVE_DIR)}")
print("=" * 60)
