# Graph-RAG Network Fault Diagnosis

Research pipeline for automated **network fault diagnosis** over **MikroTik RouterOS** and **Cisco** configurations using controlled fault injection, causal graph extraction, and Graph-RAG reasoning.

## Problem & Approach

Diagnosing misconfigurations in router scripts often requires tracing multi-hop dependencies across interfaces, firewall rules, routing tables, and NAT policies. This project structures fault diagnosis as a verifiable graph-grounded workflow:

1. **Dataset Acquisition & EDA:** Inspects and filters real RouterOS and NetConfEval configuration candidates (`eda_mikrotik.py`, `eda_netconfeval.py`, `run_rigorous_eda.py`).
2. **Controlled Fault Injection (`src/fault_injection.py`):** Converts validated MikroTik configurations into syntactically valid, semantically faulty cases with explicit ground-truth root causes, solutions, and causal graph nodes/edges across Simple, Moderate, and Multi-Hop complexity tiers.
3. **Graph-RAG Diagnosis Notebooks (`graph_rag_network_fault_diagnosis_kaggle*.ipynb`):** Evaluates graph-assisted retrieval and multi-hop root-cause reasoning on Kaggle GPUs.

## Key Files

```text
.
├── src/
│   ├── clean_mikrotik.py             # RouterOS configuration cleaning
│   ├── fault_injection.py            # Controlled fault injection & causal graph extraction
│   ├── audit_all_cases.py            # Verification audit across generated cases
│   └── build_kaggle_notebook_v2.py   # Notebook builder for Kaggle experiments
├── eda_mikrotik.py                   # Exploratory analysis for MikroTik candidates
├── eda_netconfeval.py                # Exploratory analysis for NetConfEval tasks
├── run_rigorous_eda.py               # Automated EDA and diagram export
├── figures_clean/                    # Clean methodology and EDA visualizations
├── reports/                          # Audit and analysis summaries
└── requirements.txt                  # Python dependencies
```

## Setup

```bash
pip install -r requirements.txt
python run_rigorous_eda.py
```

*Note: Raw external datasets (`datasets/`, `processed/`, `CISCO_configs-master.zip`) are excluded from version control due to file size; use `download_datasets.py` to fetch source datasets locally.*
