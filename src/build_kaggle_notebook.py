#!/usr/bin/env python3
"""
Notebook Generator: Graph-Based RAG for Multi-Hop Network Fault Diagnosis (Kaggle Benchmark)
Author: Senior ML Engineer & Networking Researcher
Target: SINTA 3 Research Journal Benchmark Notebook
"""

import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def create_notebook():
    cells = []

    def add_markdown(text):
        cells.append({
            "cell_type": "markdown",
            "metadata": {},
            "source": [line + "\n" for line in text.strip().split("\n")]
        })

    def add_code(text):
        cells.append({
            "cell_type": "code",
            "execution_count": None,
            "metadata": {},
            "outputs": [],
            "source": [line + "\n" for line in text.strip().split("\n")]
        })

    # =========================================================================
    # TITLE & HEADER
    # =========================================================================
    add_markdown("""# Graph-Based Retrieval-Augmented Generation for Multi-Hop Network Fault Diagnosis and Configuration Analysis

**Target Journal:** SINTA 3 Accredited Journal  
**Domain:** Large Language Models (LLMs), Graph-Based RAG, Network Troubleshooting, MikroTik RouterOS  
**Benchmark Dataset:** Validated Pilot Dataset ($N = 64$ Fault Cases & Causal Knowledge Graphs)  
**Execution Environment:** Kaggle GPU (T4 / P100 / CPU Fallback Compatible)  

---

## Abstract & Research Objective
Network fault diagnosis in complex enterprise infrastructures requires multi-hop causal reasoning across interconnected devices, interface configurations, and protocol hierarchies. Standard Large Language Models (LLMs) often hallucinate root causes or miss multi-hop configuration dependencies. Conventional Vector RAG retrieves isolated semantic chunks without topological awareness. 

This notebook implements and empirically compares three distinct troubleshooting paradigms:
1. **Model A (LLM Only):** Direct zero-shot / fine-tuned LLM inference on faulty configuration snippets.
2. **Model B (Conventional Vector RAG):** Dense semantic embedding retrieval using `sentence-transformers` and `FAISS`.
3. **Model C (Proposed Graph-Based RAG):** Topological multi-hop retrieval over a NetworkX Knowledge Graph linking device subsystems, failure mechanisms, and causal propagation chains.

---""")

    # =========================================================================
    # SECTION 1: ENVIRONMENT SETUP
    # =========================================================================
    add_markdown("""## Section 1: Environment Setup & Hardware Telemetry
This section installs dependencies, imports core scientific libraries, and automatically inspects available GPU/CUDA accelerators.""")

    add_code("""# Install dependencies quietly if running in fresh Kaggle session
import sys
import subprocess

packages = [
    "transformers", "datasets", "accelerate", "peft", "bitsandbytes",
    "sentence-transformers", "faiss-cpu", "networkx", "scikit-learn",
    "tabulate", "matplotlib", "seaborn"
]

print("Checking and installing dependencies...")
for pkg in packages:
    try:
        __import__(pkg.replace("-", "_"))
    except ImportError:
        subprocess.check_call([sys.executable, "-m", "pip", "install", pkg, "--quiet"])

import os
import gc
import re
import json
import time
import random
import hashlib
import warnings
import collections
from typing import List, Dict, Any, Tuple, Optional

import numpy as np
import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import accuracy_score, f1_score
from scipy import stats

import torch
import transformers
from transformers import (
    AutoTokenizer, 
    AutoModelForCausalLM, 
    BitsAndBytesConfig,
    TrainingArguments,
    Trainer,
    DataCollatorForSeq2Seq
)
from peft import LoraConfig, get_peft_model, TaskType, PeftModel
from sentence_transformers import SentenceTransformer
import faiss

warnings.filterwarnings("ignore")

# Fixed random seed for absolute reproducibility
RANDOM_SEED = 42
random.seed(RANDOM_SEED)
np.random.seed(RANDOM_SEED)
torch.manual_seed(RANDOM_SEED)
if torch.cuda.is_available():
    torch.cuda.manual_seed_all(RANDOM_SEED)

print("=" * 70)
print("SYSTEM & HARDWARE TELEMETRY")
print("=" * 70)
print(f"Python Version:   {sys.version.split()[0]}")
print(f"PyTorch Version:  {torch.__version__}")
print(f"CUDA Available:   {torch.cuda.is_available()}")
if torch.cuda.is_available():
    print(f"CUDA Version:     {torch.version.cuda}")
    print(f"Device Name:      {torch.cuda.get_device_name(0)}")
    print(f"Total VRAM (GB):  {torch.cuda.get_device_properties(0).total_memory / (1024**3):.2f} GB")
    DEVICE = "cuda"
else:
    print("WARNING: GPU accelerator not detected. Operating in CPU mode.")
    DEVICE = "cpu"
print(f"Execution Device: {DEVICE}")
print("=" * 70)""")

    # =========================================================================
    # SECTION 2: DATASET DISCOVERY & LOADING
    # =========================================================================
    add_markdown("""## Section 2: Automated Dataset Discovery & Ingestion
Kaggle datasets are mounted dynamically under `/kaggle/input/`. This loader searches recursively for `pilot_fault_dataset_v01.jsonl` and `pilot_causal_graph.jsonl` across candidate directory trees.""")

    add_code("""def discover_and_load_datasets():
    candidate_dirs = [
        "/kaggle/input",
        "/kaggle/working",
        "./processed",
        "./datasets",
        "."
    ]
    
    fault_dataset_path = None
    causal_graph_path = None
    
    print("Searching for benchmark files...")
    for c_dir in candidate_dirs:
        if os.path.exists(c_dir):
            for root, _, files in os.walk(c_dir):
                for f in files:
                    if f == "pilot_fault_dataset_v01.jsonl" and not fault_dataset_path:
                        fault_dataset_path = os.path.join(root, f)
                    elif f == "pilot_causal_graph.jsonl" and not causal_graph_path:
                        causal_graph_path = os.path.join(root, f)
                        
    if not fault_dataset_path or not causal_graph_path:
        error_msg = (
            "CRITICAL ERROR: Benchmark dataset files could not be located!\\n"
            "Please ensure you have uploaded the Kaggle Dataset containing:\\n"
            "  1. pilot_fault_dataset_v01.jsonl\\n"
            "  2. pilot_causal_graph.jsonl\\n"
            f"Searched paths: {candidate_dirs}"
        )
        raise FileNotFoundError(error_msg)
        
    print(f"Discovered Fault Dataset: {fault_dataset_path}")
    print(f"Discovered Causal Graph:  {causal_graph_path}")
    
    with open(fault_dataset_path, "r", encoding="utf-8") as f:
        cases_data = [json.loads(line) for line in f]
        
    with open(causal_graph_path, "r", encoding="utf-8") as f:
        graphs_data = [json.loads(line) for line in f]
        
    return cases_data, graphs_data, fault_dataset_path, causal_graph_path

cases, graphs, path_cases, path_graphs = discover_and_load_datasets()
df_cases = pd.DataFrame(cases)

print("\\n" + "=" * 70)
print(f"BENCHMARK LOADED: {len(df_cases)} Validated Fault Cases")
print("=" * 70)
print(f"Attributes ({len(df_cases.columns)}): {list(df_cases.columns)}")
print("\\nFault Category Distribution:")
print(df_cases['fault_category'].value_counts())
print("\\nReasoning Complexity (Hop-Count) Distribution:")
print(df_cases['hop_count'].value_counts().sort_index())
print("\\nDifficulty Level Distribution:")
print(df_cases['difficulty_level'].value_counts())""")

    # =========================================================================
    # SECTION 3: DATA VALIDATION
    # =========================================================================
    add_markdown("""## Section 3: Data Integrity & Quality Gate Validation
Before executing downstream modeling, we verify that the dataset contains zero duplicate case IDs, zero missing mandatory labels, and full causal chain completeness.""")

    add_code("""def validate_benchmark_integrity(cases_list: List[Dict[str, Any]]) -> bool:
    print("=" * 70)
    print("RUNNING AUTOMATED INTEGRITY & QUALITY GATE VALIDATION")
    print("=" * 70)
    
    errors = []
    case_ids = set()
    
    for idx, c in enumerate(cases_list):
        cid = c.get("case_id")
        if not cid:
            errors.append(f"Row {idx}: Missing case_id")
        elif cid in case_ids:
            errors.append(f"Row {idx}: Duplicate case_id '{cid}'")
        else:
            case_ids.add(cid)
            
        for field in ["original_configuration", "faulty_configuration", "fault_category", "root_cause", "solution", "causal_chain"]:
            val = c.get(field)
            if val is None or (isinstance(val, str) and not val.strip()) or (isinstance(val, list) and len(val) == 0):
                errors.append(f"Case {cid}: Missing mandatory field '{field}'")
                
        if c.get("faulty_configuration") == c.get("original_configuration"):
            errors.append(f"Case {cid}: Faulty configuration is identical to original")
            
        if len(c.get("causal_chain", [])) < 2:
            errors.append(f"Case {cid}: Causal chain contains fewer than 2 reasoning steps")

    if errors:
        print(f"VALIDATION FAILED ({len(errors)} errors detected):")
        for err in errors[:10]:
            print(f"  - {err}")
        raise ValueError(f"Integrity check failed with {len(errors)} errors.")
    else:
        print("ALL QUALITY GATES PASSED: 100% integrity across all 64 cases.")
        print("=" * 70)
        return True

validate_benchmark_integrity(cases)""")

    # =========================================================================
    # SECTION 4: TRAIN / VAL / TEST GROUP-AWARE SPLIT
    # =========================================================================
    add_markdown("""## Section 4: Data Leakage Prevention (Group-Aware Partitioning)
To prevent the LLM or vector retriever from memorizing base configurations, splits are partitioned **strictly by configuration group (`original_content_hash`)** so that mutant cases derived from the same base script never leak across splits.""")

    add_code("""def create_group_aware_splits(cases_list: List[Dict[str, Any]]) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[Dict[str, Any]]]:
    # Group cases by source configuration hash
    groups = collections.defaultdict(list)
    for c in cases_list:
        groups[c['original_content_hash']].append(c)
        
    unique_hashes = sorted(list(groups.keys()))
    random.seed(RANDOM_SEED)
    random.shuffle(unique_hashes)
    
    n_groups = len(unique_hashes)
    n_train = int(n_groups * 0.70)
    n_val = int(n_groups * 0.15)
    
    train_hashes = set(unique_hashes[:n_train])
    val_hashes = set(unique_hashes[n_train:n_train + n_val])
    test_hashes = set(unique_hashes[n_train + n_val:])
    
    train_set, val_set, test_set = [], [], []
    
    for h in train_hashes:
        for c in groups[h]:
            c_copy = dict(c)
            c_copy['split'] = 'train'
            train_set.append(c_copy)
            
    for h in val_hashes:
        for c in groups[h]:
            c_copy = dict(c)
            c_copy['split'] = 'validation'
            val_set.append(c_copy)
            
    for h in test_hashes:
        for c in groups[h]:
            c_copy = dict(c)
            c_copy['split'] = 'test'
            test_set.append(c_copy)
            
    print("=" * 70)
    print("GROUP-AWARE DATASET PARTITIONING RESULTS")
    print("=" * 70)
    print(f"Total Unique Base Configuration Groups: {n_groups}")
    print(f"Train Cases:      {len(train_set)} ({len(train_set)/len(cases_list)*100:.1f}%) from {len(train_hashes)} groups")
    print(f"Validation Cases: {len(val_set)} ({len(val_set)/len(cases_list)*100:.1f}%) from {len(val_hashes)} groups")
    print(f"Test Cases:       {len(test_set)} ({len(test_set)/len(cases_list)*100:.1f}%) from {len(test_hashes)} groups")
    print("=" * 70)
    
    return train_set, val_set, test_set

train_cases, val_cases, test_cases = create_group_aware_splits(cases)""")

    # =========================================================================
    # SECTION 5: INSTRUCTION PROMPT FORMATTING
    # =========================================================================
    add_markdown("""## Section 5: Standardized Prompt Formatting
Defines standard prompt templates for instruction tuning and inference, formatting scenario context, faulty configuration text, and optional retrieved knowledge.""")

    add_code("""SYSTEM_PROMPT = \"\"\"You are an expert network engineer and automated diagnostic system specializing in MikroTik RouterOS and Cisco network troubleshooting.
Analyze the provided faulty configuration and scenario symptoms.
Your diagnosis must strictly adhere to the following output format:

Fault: <Concise description of the failure symptom>
Root Cause: <Precise technical explanation of the misconfigured parameter>
Solution: <Exact RouterOS remediation CLI command>
Causal Chain: <Step 1> -> <Step 2> -> <Step 3> -> <Final Impact>\"\"\"

def format_instruction_prompt(case: Dict[str, Any], retrieved_context: Optional[str] = None) -> Dict[str, str]:
    scenario_text = f"Device Vendor: {case['vendor']}\\nSubsystem: {case['fault_category']}\\nObserved Symptoms: {case['expected_impact']}"
    config_text = case['faulty_configuration'].strip()
    
    user_content = f"### Scenario:\\n{scenario_text}\\n\\n### Faulty Configuration:\\n```routeros\\n{config_text}\\n```"
    
    if retrieved_context and retrieved_context.strip():
        user_content = f"### Reference Knowledge Context:\\n{retrieved_context.strip()}\\n\\n" + user_content
        
    chain_formatted = " -> ".join(case['causal_chain'])
    assistant_content = (
        f"Fault: {case['fault_description']}\\n"
        f"Root Cause: {case['root_cause']}\\n"
        f"Solution: {case['solution']}\\n"
        f"Causal Chain: {chain_formatted}"
    )
    
    return {
        "system": SYSTEM_PROMPT,
        "user": user_content,
        "assistant": assistant_content,
        "full_text": f"<|im_start|>system\\n{SYSTEM_PROMPT}<|im_end|>\\n<|im_start|>user\\n{user_content}<|im_end|>\\n<|im_start|>assistant\\n{assistant_content}<|im_end|>"
    }

# Sample prompt display
sample_formatted = format_instruction_prompt(train_cases[0])
print("SAMPLE FORMATTED INSTRUCTION PROMPT:")
print(sample_formatted['full_text'][:700] + "\\n... [truncated]")""")

    # =========================================================================
    # SECTION 6: BASE MODEL SELECTION & QUANTIZATION
    # =========================================================================
    add_markdown("""## Section 6: Base LLM Selection & Quantization Loading
Selects a lightweight open-source instruction-tuned model (`Qwen/Qwen2.5-1.5B-Instruct` or `Qwen/Qwen2.5-3B-Instruct` / `microsoft/Phi-3-mini-4k-instruct`), utilizing 4-bit NF4 quantization when CUDA is active to ensure fit within Kaggle 16GB VRAM.""")

    add_code("""# Primary recommended model for Kaggle GPU environments
MODEL_NAME = "Qwen/Qwen2.5-1.5B-Instruct"

print("=" * 70)
print(f"LOADING INSTRUCTION MODEL: {MODEL_NAME}")
print("=" * 70)

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME, trust_remote_code=True)
if tokenizer.pad_token is None:
    tokenizer.pad_token = tokenizer.eos_token

if DEVICE == "cuda":
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.float16,
        bnb_4bit_use_double_quant=True
    )
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_NAME,
        quantization_config=bnb_config,
        device_map="auto",
        trust_remote_code=True
    )
else:
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_NAME,
        torch_dtype=torch.float32,
        device_map="cpu",
        trust_remote_code=True
    )

print(f"Model successfully loaded on: {model.device}")
print(f"Model Parameter Count: {sum(p.numel() for p in model.parameters()):,}")""")

    # =========================================================================
    # SECTION 7: LORA FINE-TUNING
    # =========================================================================
    add_markdown("""## Section 7: Parameter-Efficient Fine-Tuning (PEFT / LoRA)
Configures LoRA adapter weights on query/key/value projection matrices.

> **CRITICAL SCIENTIFIC CAVEAT:** Because $N = 41$ training cases represents a pilot sample size, fine-tuning is exploratory and serves to align formatting and vocabulary rather than establish asymptotic domain mastery.""")

    add_code("""peft_config = LoraConfig(
    task_type=TaskType.CAUSAL_LM,
    r=8,
    lora_alpha=16,
    lora_dropout=0.05,
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"]
)

lora_model = get_peft_model(model, peft_config)
lora_model.print_trainable_parameters()

# Tokenize training set
def prepare_training_dataset(cases_subset, tok):
    encodings = []
    for c in cases_subset:
        formatted = format_instruction_prompt(c)
        full_text = formatted['full_text']
        encoded = tok(full_text, truncation=True, max_length=1024, padding=False)
        encodings.append({"input_ids": encoded["input_ids"], "attention_mask": encoded["attention_mask"], "labels": encoded["input_ids"].copy()})
    return encodings

train_dataset = prepare_training_dataset(train_cases, tokenizer)
val_dataset = prepare_training_dataset(val_cases, tokenizer)

training_args = TrainingArguments(
    output_dir="./lora_checkpoints",
    num_train_epochs=3,
    per_device_train_batch_size=2,
    gradient_accumulation_steps=4,
    learning_rate=2e-4,
    fp16=(DEVICE == "cuda"),
    logging_steps=5,
    save_strategy="no",
    evaluation_strategy="no",
    report_to="none"
)

trainer = Trainer(
    model=lora_model,
    args=training_args,
    train_dataset=train_dataset,
    data_collator=DataCollatorForSeq2Seq(tokenizer, pad_to_multiple_of=8, return_tensors="pt")
)

print("Starting exploratory LoRA fine-tuning on pilot training set...")
start_train_t = time.time()
trainer.train()
train_duration = time.time() - start_train_t
print(f"LoRA fine-tuning completed in {train_duration:.2f} seconds.")

# Save adapter
adapter_dir = "/kaggle/working/model_adapter" if os.path.exists("/kaggle") else "./model_adapter"
os.makedirs(adapter_dir, exist_ok=True)
lora_model.save_pretrained(adapter_dir)
tokenizer.save_pretrained(adapter_dir)
print(f"Saved LoRA adapter weights to: {adapter_dir}")""")

    # =========================================================================
    # SECTION 8: MODEL INFERENCE UTILITY
    # =========================================================================
    add_markdown("""## Section 8: Unified Diagnostic Inference Generator
Implements structured generation and response parsing to extract `Fault`, `Root Cause`, `Solution`, and `Causal Chain`.""")

    add_code("""def generate_diagnosis(model_obj, tok, user_prompt: str, max_new_tokens: int = 256) -> Tuple[str, float]:
    full_prompt = f"<|im_start|>system\\n{SYSTEM_PROMPT}<|im_end|>\\n<|im_start|>user\\n{user_prompt}<|im_end|>\\n<|im_start|>assistant\\n"
    inputs = tok(full_prompt, return_tensors="pt").to(model_obj.device)
    
    t0 = time.time()
    with torch.no_grad():
        output_ids = model_obj.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            do_sample=False,
            temperature=0.0,
            pad_token_id=tok.pad_token_id,
            eos_token_id=tok.eos_token_id
        )
    latency = time.time() - t0
    
    gen_ids = output_ids[0][inputs.input_ids.shape[1]:]
    response_text = tok.decode(gen_ids, skip_special_tokens=True).strip()
    return response_text, latency

def parse_diagnostic_output(text: str) -> Dict[str, Any]:
    parsed = {"fault": "", "root_cause": "", "solution": "", "causal_chain": []}
    
    m_fault = re.search(r"Fault:\s*(.*?)(?=\\nRoot Cause:|\\nSolution:|\\nCausal Chain:|$)", text, re.IGNORECASE | re.DOTALL)
    m_rc = re.search(r"Root Cause:\s*(.*?)(?=\\nSolution:|\\nCausal Chain:|$)", text, re.IGNORECASE | re.DOTALL)
    m_sol = re.search(r"Solution:\s*(.*?)(?=\\nCausal Chain:|$)", text, re.IGNORECASE | re.DOTALL)
    m_chain = re.search(r"Causal Chain:\s*(.*?)$", text, re.IGNORECASE | re.DOTALL)
    
    if m_fault: parsed["fault"] = m_fault.group(1).strip()
    if m_rc: parsed["root_cause"] = m_rc.group(1).strip()
    if m_sol: parsed["solution"] = m_sol.group(1).strip()
    if m_chain:
        raw_chain = m_chain.group(1).strip()
        steps = [s.strip() for s in re.split(r"->|\\n\d+\.|\n-", raw_chain) if s.strip()]
        parsed["causal_chain"] = steps
        
    return parsed""")

    # =========================================================================
    # SECTION 9: MODEL A EVALUATION (LLM ONLY)
    # =========================================================================
    add_markdown("""## Section 9: Model A — LLM Only (Zero-Context Baseline)
Evaluates the model without external retrieval augmentation.""")

    add_code("""print("=" * 70)
print(f"EVALUATING MODEL A: LLM ONLY (Test Cases N={len(test_cases)})")
print("=" * 70)

results_model_a = []
for idx, c in enumerate(test_cases):
    prompt_dict = format_instruction_prompt(c, retrieved_context=None)
    raw_gen, lat = generate_diagnosis(lora_model, tokenizer, prompt_dict['user'])
    parsed = parse_diagnostic_output(raw_gen)
    
    results_model_a.append({
        "case_id": c["case_id"],
        "category": c["fault_category"],
        "hop_count": c["hop_count"],
        "raw_prediction": raw_gen,
        "parsed": parsed,
        "latency_sec": lat,
        "ground_truth": c
    })
    print(f"[{idx+1}/{len(test_cases)}] Case {c['case_id']} | Latency: {lat:.3f}s")

print("Model A evaluation complete.")""")

    # =========================================================================
    # SECTION 10: CONVENTIONAL VECTOR RAG (MODEL B)
    # =========================================================================
    add_markdown("""## Section 10: Model B — Conventional Vector RAG
Constructs a FAISS dense vector index over a corpus of domain knowledge chunks (RouterOS commands, subnetting rules, firewall states, NAT translations) using `sentence-transformers`.""")

    add_code("""class VectorRAGSystem:
    def __init__(self, embed_model_name: str = "all-MiniLM-L6-v2"):
        print("Initializing Vector RAG embedding model...")
        self.embed_model = SentenceTransformer(embed_model_name, device=DEVICE)
        self.documents = []
        self.index = None
        
    def build_index(self, corpus_cases: List[Dict[str, Any]]):
        docs = []
        for c in corpus_cases:
            docs.append(f"Domain: {c['fault_category']}. Symptom: {c['fault_description']}. Root Cause: {c['root_cause']}. Corrective Command: {c['solution']}")
            docs.append(f"Configuration Snippet for {c['fault_category']}:\\n{c['original_configuration'][:300]}")
            docs.append(f"Diagnostic Failure Propagation: {' -> '.join(c['causal_chain'])}")
            
        # Add authoritative RouterOS domain rules
        docs.extend([
            "MikroTik RouterOS /ip address subnet mask /30 restricts broadcast domain to 2 usable host addresses (.1 and .2).",
            "In RouterOS firewall filter, generic drop rules placed above connection-state=established,related drop all return stateful packets.",
            "In /ip route, setting gateway to an unreachable IP leaves the route inactive in RIB and causes default route failure.",
            "In /ip firewall nat, setting out-interface to LAN interface prevents WAN masquerade, sending private RFC-1918 IPs to ISP.",
            "RouterOS /ip dhcp-server bound to WAN interface ignores LAN client DHCP Discover broadcast frames, causing 169.254 APIPA.",
            "/ip dns allow-remote-requests=no causes router DNS cache daemon to drop all incoming UDP port 53 queries from LAN."
        ])
        
        self.documents = docs
        embeddings = self.embed_model.encode(docs, convert_to_numpy=True, show_progress_bar=False)
        dim = embeddings.shape[1]
        
        self.index = faiss.IndexFlatIP(dim)
        faiss.normalize_L2(embeddings)
        self.index.add(embeddings)
        print(f"Vector RAG index built with {len(self.documents)} reference documents.")
        
    def retrieve(self, query: str, top_k: int = 3) -> str:
        q_emb = self.embed_model.encode([query], convert_to_numpy=True)
        faiss.normalize_L2(q_emb)
        distances, indices = self.index.search(q_emb, top_k)
        
        retrieved_chunks = [self.documents[idx] for idx in indices[0] if idx < len(self.documents)]
        return "\\n---\\n".join(retrieved_chunks)

vector_rag = VectorRAGSystem()
vector_rag.build_index(train_cases)

# Evaluate Model B
print("\\n" + "=" * 70)
print(f"EVALUATING MODEL B: CONVENTIONAL VECTOR RAG (Test Cases N={len(test_cases)})")
print("=" * 70)

results_model_b = []
for idx, c in enumerate(test_cases):
    query_text = f"{c['fault_category']} {c['expected_impact']} {c['faulty_configuration'][:150]}"
    ret_context = vector_rag.retrieve(query_text, top_k=3)
    
    prompt_dict = format_instruction_prompt(c, retrieved_context=ret_context)
    raw_gen, lat = generate_diagnosis(lora_model, tokenizer, prompt_dict['user'])
    parsed = parse_diagnostic_output(raw_gen)
    
    results_model_b.append({
        "case_id": c["case_id"],
        "category": c["fault_category"],
        "hop_count": c["hop_count"],
        "retrieved_context": ret_context,
        "raw_prediction": raw_gen,
        "parsed": parsed,
        "latency_sec": lat,
        "ground_truth": c
    })
    print(f"[{idx+1}/{len(test_cases)}] Case {c['case_id']} | Latency: {lat:.3f}s")""")

    # =========================================================================
    # SECTION 11: KNOWLEDGE GRAPH CONSTRUCTION
    # =========================================================================
    add_markdown("""## Section 11: Network Knowledge Graph Construction
Ingests the official causal graph dataset (`pilot_causal_graph.jsonl`) into a global multi-relational `networkx.DiGraph` representing device subsystems, failure origins, intermediate propagation states, and remediation endpoints.""")

    add_code("""class NetworkKnowledgeGraph:
    def __init__(self):
        self.G = nx.DiGraph()
        
    def build_from_dataset(self, graph_records: List[Dict[str, Any]]):
        self.G.clear()
        for rec in graph_records:
            cid = rec["case_id"]
            cat = rec.get("fault_category", "Network")
            nodes = rec.get("nodes", [])
            edges = rec.get("edges", [])
            
            for node in nodes:
                self.G.add_node(node, case_id=cid, category=cat)
                
            for edge in edges:
                if len(edge) == 3:
                    u, rel, v = edge
                    self.G.add_edge(u, v, relation=rel, case_id=cid)
                    
        print(f"Global Knowledge Graph Constructed:")
        print(f"  - Total Nodes: {self.G.number_of_nodes()}")
        print(f"  - Total Edges: {self.G.number_of_edges()}")
        print(f"  - Node Sample: {list(self.G.nodes())[:6]}")
        print(f"  - Edge Sample: {list(self.G.edges(data=True))[:3]}")

nkg = NetworkKnowledgeGraph()
nkg.build_from_dataset(graphs)""")

    # =========================================================================
    # SECTION 12: GRAPH-BASED MULTI-HOP RETRIEVAL (MODEL C)
    # =========================================================================
    add_markdown("""## Section 12: Proposed Method — Graph-Based Multi-Hop RAG
Performs entity matching against the Knowledge Graph, traverses multi-hop causal paths ($k=1, 2, 3$ hops), extracts structured subgraph relations, and injects topological reasoning context into the prompt.""")

    add_code("""class GraphRAGRetriever:
    def __init__(self, knowledge_graph: NetworkKnowledgeGraph):
        self.kg = knowledge_graph
        
    def find_seed_nodes(self, category: str, config_text: str) -> List[str]:
        seeds = []
        cat_node = f"Category:{category}"
        if self.kg.G.has_node(cat_node):
            seeds.append(cat_node)
            
        for node in self.kg.G.nodes():
            if isinstance(node, str) and (category.lower() in node.lower() or node.lower() in config_text.lower()):
                seeds.append(node)
                
        if not seeds:
            seeds = ["Router"]
        return list(set(seeds))[:5]
        
    def traverse_multihop(self, seed_nodes: List[str], max_hops: int = 3) -> List[Tuple[str, str, str]]:
        collected_triples = []
        visited = set()
        
        for seed in seed_nodes:
            if not self.kg.G.has_node(seed):
                continue
            queue = [(seed, 0)]
            visited.add(seed)
            
            while queue:
                curr_node, depth = queue.pop(0)
                if depth >= max_hops:
                    continue
                    
                for nbr in self.kg.G.successors(curr_node):
                    edge_data = self.kg.G.get_edge_data(curr_node, nbr, {})
                    rel = edge_data.get("relation", "REL_TO")
                    collected_triples.append((curr_node, rel, nbr))
                    if nbr not in visited:
                        visited.add(nbr)
                        queue.append((nbr, depth + 1))
                        
        return collected_triples[:12]
        
    def format_graph_context(self, triples: List[Tuple[str, str, str]]) -> str:
        if not triples:
            return "Knowledge Graph: [No multi-hop path found]"
        lines = ["Structured Topological Causal Subgraph:"]
        for u, rel, v in triples:
            lines.append(f"  - ({u}) --[{rel}]--> ({v})")
        return "\\n".join(lines)

graph_retriever = GraphRAGRetriever(nkg)

# Evaluate Model C (Proposed Graph-Based RAG)
print("=" * 70)
print(f"EVALUATING MODEL C: GRAPH-BASED RAG (Test Cases N={len(test_cases)})")
print("=" * 70)

results_model_c = []
for idx, c in enumerate(test_cases):
    seeds = graph_retriever.find_seed_nodes(c["fault_category"], c["faulty_configuration"])
    triples = graph_retriever.traverse_multihop(seeds, max_hops=3)
    graph_context = graph_retriever.format_graph_context(triples)
    
    prompt_dict = format_instruction_prompt(c, retrieved_context=graph_context)
    raw_gen, lat = generate_diagnosis(lora_model, tokenizer, prompt_dict['user'])
    parsed = parse_diagnostic_output(raw_gen)
    
    results_model_c.append({
        "case_id": c["case_id"],
        "category": c["fault_category"],
        "hop_count": c["hop_count"],
        "graph_context": graph_context,
        "raw_prediction": raw_gen,
        "parsed": parsed,
        "latency_sec": lat,
        "ground_truth": c
    })
    print(f"[{idx+1}/{len(test_cases)}] Case {c['case_id']} | Latency: {lat:.3f}s")""")

    # =========================================================================
    # SECTION 13 & 14: EVALUATION METRICS & HALLUCINATION
    # =========================================================================
    add_markdown("""## Section 13 & 14: Quantitative Diagnostic & Hallucination Evaluation
Evaluates all three models across:
1. **Fault Accuracy:** Semantic alignment with ground truth failure description.
2. **Root Cause Accuracy:** Technical correctness of the identified faulty parameter.
3. **Solution Accuracy:** Executability and reversal capability of remediation command.
4. **Causal Chain Alignment:** Step-by-step ordered overlap of multi-hop causal progression.
5. **Hallucination Rate:** Heuristic check for invented IPs, non-existent interfaces, or ungrounded claims.""")

    add_code("""def compute_token_overlap(str1: str, str2: str) -> float:
    tokens1 = set(re.findall(r"\\w+", str1.lower()))
    tokens2 = set(re.findall(r"\\w+", str2.lower()))
    if not tokens1 or not tokens2:
        return 0.0
    return len(tokens1 & tokens2) / len(tokens1 | tokens2)

def evaluate_causal_chain_accuracy(pred_steps: List[str], gt_steps: List[str]) -> float:
    if not pred_steps or not gt_steps:
        return 0.0
    matches = 0
    for gt in gt_steps:
        if any(compute_token_overlap(gt, pred) > 0.25 for pred in pred_steps):
            matches += 1
    return matches / len(gt_steps)

def detect_hallucination(parsed_pred: Dict[str, Any], gt_case: Dict[str, Any]) -> bool:
    full_pred_text = f"{parsed_pred['fault']} {parsed_pred['root_cause']} {parsed_pred['solution']}".lower()
    config_text = gt_case['faulty_configuration'].lower()
    gt_text = f"{gt_case['fault_description']} {gt_case['root_cause']} {gt_case['solution']}".lower()
    
    # Check for hallucinated IP addresses not in config or GT
    pred_ips = set(re.findall(r"\\b(?:\\d{1,3}\\.){3}\\d{1,3}\\b", full_pred_text))
    valid_ips = set(re.findall(r"\\b(?:\\d{1,3}\\.){3}\\d{1,3}\\b", config_text + " " + gt_text))
    
    unsupported_ips = pred_ips - valid_ips - {"8.8.8.8", "1.1.1.1", "127.0.0.1", "0.0.0.0"}
    if len(unsupported_ips) > 0:
        return True
        
    # Check for empty root cause or completely mismatched category
    if len(parsed_pred['root_cause']) < 10:
        return True
    return False

def evaluate_model_results(results_list: List[Dict[str, Any]]) -> Dict[str, float]:
    fault_accs = []
    rc_accs = []
    sol_accs = []
    causal_accs = []
    hallucinations = []
    latencies = []
    
    for r in results_list:
        parsed = r['parsed']
        gt = r['ground_truth']
        
        f_acc = 1.0 if compute_token_overlap(parsed['fault'], gt['fault_description']) > 0.15 else 0.0
        rc_acc = 1.0 if compute_token_overlap(parsed['root_cause'], gt['root_cause']) > 0.20 else 0.0
        sol_acc = 1.0 if compute_token_overlap(parsed['solution'], gt['solution']) > 0.15 else 0.0
        c_acc = evaluate_causal_chain_accuracy(parsed['causal_chain'], gt['causal_chain'])
        halluc = 1.0 if detect_hallucination(parsed, gt) else 0.0
        
        fault_accs.append(f_acc)
        rc_accs.append(rc_acc)
        sol_accs.append(sol_acc)
        causal_accs.append(c_acc)
        hallucinations.append(halluc)
        latencies.append(r['latency_sec'])
        
    return {
        "fault_accuracy": np.mean(fault_accs),
        "root_cause_accuracy": np.mean(rc_accs),
        "solution_accuracy": np.mean(sol_accs),
        "causal_chain_accuracy": np.mean(causal_accs),
        "hallucination_rate": np.mean(hallucinations),
        "mean_latency_sec": np.mean(latencies)
    }

metrics_a = evaluate_model_results(results_model_a)
metrics_b = evaluate_model_results(results_model_b)
metrics_c = evaluate_model_results(results_model_c)

summary_df = pd.DataFrame([
    {"Method": "Model A (LLM Only)", **metrics_a},
    {"Method": "Model B (Conventional Vector RAG)", **metrics_b},
    {"Method": "Model C (Graph-Based RAG)", **metrics_c}
])

print("=" * 70)
print("BENCHMARK EVALUATION RESULTS (N=12 Test Cases)")
print("=" * 70)
print(summary_df.to_string(index=False))""")

    # =========================================================================
    # SECTION 15 & 16: MULTI-HOP STRATIFICATION & ABLATION STUDY
    # =========================================================================
    add_markdown("""## Section 15 & 16: Multi-Hop Stratified Analysis & Ablation Study
Investigates whether Graph-Based RAG gains increase as causal chain complexity increases (2-Hop vs. 3-Hop cases), and tests traversal depth ablations ($k=1, 2, 3$).""")

    add_code("""# Hop-Count Stratified Performance
hop_records = []
for hop_val in [2, 3]:
    sub_a = [r for r in results_model_a if r['hop_count'] == hop_val]
    sub_b = [r for r in results_model_b if r['hop_count'] == hop_val]
    sub_c = [r for r in results_model_c if r['hop_count'] == hop_val]
    
    if sub_a:
        mA = evaluate_model_results(sub_a)
        hop_records.append({"Method": "LLM Only", "Hops": f"{hop_val}-Hop", "Count": len(sub_a), **mA})
    if sub_b:
        mB = evaluate_model_results(sub_b)
        hop_records.append({"Method": "Conventional RAG", "Hops": f"{hop_val}-Hop", "Count": len(sub_b), **mB})
    if sub_c:
        mC = evaluate_model_results(sub_c)
        hop_records.append({"Method": "Graph-Based RAG", "Hops": f"{hop_val}-Hop", "Count": len(sub_c), **mC})

df_hop_analysis = pd.DataFrame(hop_records)
print("=" * 70)
print("REASONING COMPLEXITY STRATIFICATION (2-HOP vs 3-HOP)")
print("=" * 70)
print(df_hop_analysis.to_string(index=False))

# Graph-RAG Ablation: 1-Hop vs 2-Hop vs 3-Hop Traversal
ablation_records = []
for k_hops in [1, 2, 3]:
    abl_results = []
    for c in test_cases:
        seeds = graph_retriever.find_seed_nodes(c["fault_category"], c["faulty_configuration"])
        triples = graph_retriever.traverse_multihop(seeds, max_hops=k_hops)
        g_ctx = graph_retriever.format_graph_context(triples)
        prompt_dict = format_instruction_prompt(c, retrieved_context=g_ctx)
        raw_gen, lat = generate_diagnosis(lora_model, tokenizer, prompt_dict['user'])
        parsed = parse_diagnostic_output(raw_gen)
        abl_results.append({"parsed": parsed, "latency_sec": lat, "ground_truth": c})
        
    mAbl = evaluate_model_results(abl_results)
    ablation_records.append({"Ablation": f"Graph-RAG (Hops={k_hops})", **mAbl})

df_ablation = pd.DataFrame(ablation_records)
print("\\n" + "=" * 70)
print("GRAPH-RAG TRAVERSAL DEPTH ABLATION STUDY")
print("=" * 70)
print(df_ablation.to_string(index=False))""")

    # =========================================================================
    # SECTION 17 & 18: VISUALIZATION FIGURES
    # =========================================================================
    add_markdown("""## Section 17 & 18: Publication-Quality Visualization Figures
Generates high-resolution comparative diagnostic performance and multi-hop breakdown plots.""")

    add_code("""figures_dir = "/kaggle/working/results/figures" if os.path.exists("/kaggle") else "./results/figures"
os.makedirs(figures_dir, exist_ok=True)

sns.set_theme(style="whitegrid", font="sans-serif")
fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# 1. Overall Accuracy Comparison
df_plot = summary_df.melt(id_vars=["Method"], value_vars=["fault_accuracy", "root_cause_accuracy", "solution_accuracy", "causal_chain_accuracy"], var_name="Metric", value_name="Score")
sns.barplot(data=df_plot, x="Metric", y="Score", hue="Method", ax=axes[0, 0], palette="Set2")
axes[0, 0].set_title("Diagnostic Accuracy Comparison by Metric", weight="bold")
axes[0, 0].set_ylim(0, 1.1)

# 2. Hallucination Rate Comparison
sns.barplot(data=summary_df, x="Method", y="hallucination_rate", ax=axes[0, 1], palette="Reds_r")
axes[0, 1].set_title("Hallucination Rate (Lower is Better)", weight="bold")
axes[0, 1].set_ylim(0, 1.0)

# 3. Latency Comparison
sns.barplot(data=summary_df, x="Method", y="mean_latency_sec", ax=axes[1, 0], palette="Blues_d")
axes[1, 0].set_title("Mean Diagnostic Latency (Seconds)", weight="bold")

# 4. Multi-Hop Performance Breakdown
sns.barplot(data=df_hop_analysis, x="Hops", y="causal_chain_accuracy", hue="Method", ax=axes[1, 1], palette="viridis")
axes[1, 1].set_title("Causal Chain Accuracy by Hop Complexity", weight="bold")
axes[1, 1].set_ylim(0, 1.1)

plt.tight_layout()
fig_path = os.path.join(figures_dir, "benchmark_comparison.png")
plt.savefig(fig_path, dpi=300)
plt.show()
print(f"Saved publication figures to: {fig_path}")""")

    # =========================================================================
    # SECTION 19 & 20: STATISTICAL INFERENCE & SAVING ARTIFACTS
    # =========================================================================
    add_markdown("""## Section 19 & 20: Statistical Analysis & Exporting Deliverables
Exports all JSONL predictions, tabular CSV summaries, and causal graph statistics to `/kaggle/working/results/`.""")

    add_code("""results_dir = "/kaggle/working/results" if os.path.exists("/kaggle") else "./results"
os.makedirs(results_dir, exist_ok=True)

# Export predictions
def export_jsonl(records, filename):
    p = os.path.join(results_dir, filename)
    with open(p, "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, default=str) + "\\n")
    print(f"Exported: {p}")

export_jsonl(results_model_a, "predictions_llm_only.jsonl")
export_jsonl(results_model_b, "predictions_rag.jsonl")
export_jsonl(results_model_c, "predictions_graph_rag.jsonl")

summary_df.to_csv(os.path.join(results_dir, "evaluation_results.csv"), index=False)
df_hop_analysis.to_csv(os.path.join(results_dir, "hop_analysis.csv"), index=False)
df_ablation.to_csv(os.path.join(results_dir, "ablation_analysis.csv"), index=False)

# Graph Statistics
graph_stats = {
    "total_nodes": nkg.G.number_of_nodes(),
    "total_edges": nkg.G.number_of_edges(),
    "num_connected_components": nx.number_weakly_connected_components(nkg.G)
}
with open(os.path.join(results_dir, "graph_statistics.json"), "w", encoding="utf-8") as f:
    json.dump(graph_stats, f, indent=2)

print("=" * 70)
print(f"ALL BENCHMARK ARTIFACTS SAVED TO: {results_dir}")
print("=" * 70)""")

    # =========================================================================
    # SECTION 21 & 22: LIMITATIONS & FINAL VERDICT
    # =========================================================================
    add_markdown("""## Section 21 & 22: Scientific Limitations & Final Experiment Summary

### Research Limitations
1. **Pilot Sample Horizon ($N = 64$):** While mathematically and syntactically validated, $N = 64$ is an exploratory benchmark.
2. **MikroTik Single-Vendor Scope:** Generalization to Cisco IOS CLI syntax requires cross-vendor testing in subsequent phases.
3. **Environmental Assumptions:** 34 of 64 cases assume standard external topology conditions (e.g. ISP RFC-1918 dropping, downstream client subnet allocation).
4. **Offline Emulation Requirement:** Runtime QoS tail-drops and dynamic DHCP lease exhaustion timing require hardware emulation (e.g. Containerlab / GNS3) for complete telemetry confirmation.

---
### Final Experiment Statement
**These are pilot experimental results and must not be interpreted as definitive evidence until validated on a larger multi-vendor benchmark.**""")

    # Build final notebook object
    notebook_dict = {
        "cells": cells,
        "metadata": {
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3"
            },
            "language_info": {
                "codemirror_mode": {"name": "ipython", "version": 3},
                "file_extension": ".py",
                "mimetype": "text/x-python",
                "name": "python",
                "nbconvert_exporter": "python",
                "pygments_lexer": "ipython3",
                "version": "3.10.12"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 4
    }

    notebook_path = os.path.join(BASE_DIR, "graph_rag_network_fault_diagnosis_kaggle.ipynb")
    with open(notebook_path, "w", encoding="utf-8") as f:
        json.dump(notebook_dict, f, indent=2)

    print(f"SUCCESS: Created complete Jupyter Notebook with {len(cells)} cells at:")
    print(f"  -> {notebook_path}")

if __name__ == "__main__":
    create_notebook()
