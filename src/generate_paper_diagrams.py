import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, ArrowStyle
import numpy as np
import os

# Set global matplotlib style
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial', 'Helvetica']
plt.rcParams['mathtext.fontset'] = 'dejavusans'

output_dir = os.path.join("results", "figures")
os.makedirs(output_dir, exist_ok=True)

# ==============================================================================
# FIGURE 1: RESEARCH WORKFLOW (Alur Penelitian)
# ==============================================================================
def draw_figure_1():
    fig, ax = plt.subplots(figsize=(12, 16), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    # Color Palette (Scientific publication style)
    c_blue = "#1E40AF"      # Dark Blue
    c_teal = "#0F766E"      # Teal
    c_slate = "#334155"     # Slate Gray
    c_indigo = "#4338CA"    # Indigo
    c_amber = "#D97706"     # Amber
    c_emerald = "#047857"   # Emerald
    c_rose = "#BE123C"      # Rose

    def draw_box(x, y, w, h, title, subtitle="", color="#2563EB", bg_color="#EFF6FF"):
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.6,rounding_size=1.2",
                           ec=color, fc=bg_color, lw=1.8, zorder=2)
        ax.add_patch(p)
        if subtitle:
            ax.text(x + w/2, y + h*0.62, title, ha="center", va="center", fontsize=11, fontweight="bold", color=color, zorder=3)
            ax.text(x + w/2, y + h*0.28, subtitle, ha="center", va="center", fontsize=8.5, color="#334155", zorder=3)
        else:
            ax.text(x + w/2, y + h/2, title, ha="center", va="center", fontsize=10.5, fontweight="bold", color=color, zorder=3)

    def draw_arrow(x1, y1, x2, y2, label=""):
        arrow = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=ArrowStyle("Simple", head_length=6, head_width=6, tail_width=1.5),
                                color="#475569", lw=1.2, zorder=1)
        ax.add_patch(arrow)
        if label:
            ax.text((x1+x2)/2 + 2, (y1+y2)/2, label, fontsize=8, color="#475569", fontweight="semibold")

    # Title Banner
    ax.text(50, 97.5, "Gambar 1: Alur Metodologi Penelitian End-to-End", ha="center", va="center",
            fontsize=15, fontweight="bold", color="#0F172A")
    ax.text(50, 95.5, "(Multi-Hop Graph-RAG Network Fault Diagnosis Benchmark Workflow)", ha="center", va="center",
            fontsize=10, fontstyle="italic", color="#475569")

    # Flow Steps
    # 1. Dataset Acquisition
    draw_box(20, 88, 60, 5.0, "1. Dataset Acquisition & Initial Screening", 
             "Sumber: vivek-dodia/mikrotik-github-repos (Hugging Face) | 62.581 Berkas Mentah", c_blue, "#EFF6FF")
    draw_arrow(50, 88, 50, 83)

    # 2. 4-Stage Cleaning
    draw_box(15, 76.5, 70, 6.5, "2. Four-Stage Deterministic Data Cleaning & Validation", 
             "Stage 1: Hapus Kosong (12.459) | Stage 2: Hapus Trivial (<15B) | Stage 3: Hapus Web/PHP/C (48.012)\nStage 4: Verifikasi Sintaks Aktif RouterOS & Ekstraksi Entitas Jaringan", c_teal, "#F0FDFA")
    draw_arrow(50, 76.5, 50, 71.5)

    # 3. Clean Configs
    draw_box(22, 66.5, 56, 5.0, "3. 340 Konfigurasi Bersih Terverifikasi (Clean Dataset)", 
             "Canonical Unique Configurations (processed/mikrotik_clean_v01.csv)", c_indigo, "#EEF2FF")
    draw_arrow(50, 66.5, 50, 61.5)

    # 4. Fault Injection & Knowledge Graph
    draw_box(12, 53.5, 76, 8.0, "4. Controlled Semantic Fault Injection & Knowledge Graph Generation", 
             "Mutasi Semantik pada 12 Kategori Jaringan (Subnet, Routing, Filter, NAT, DHCP, DNS, Bridge, VPN, QoS)\n"
             "Ekstraksi Pasangan Ground Truth: Parameter Defect → State Failure → Multi-Hop Causal Chain", c_rose, "#FFF1F2")
    draw_arrow(50, 53.5, 50, 48.5)

    # 5. Benchmark & Audit
    draw_box(18, 43.5, 64, 5.0, "5. 64 Validated Fault Cases & 64 Causal Knowledge Graphs", 
             "Audit Semantik & Multi-Hop 9 Dimensi (100% Valid, Bebas Halusinasi, 45 Unique Hash Groups)", c_emerald, "#ECFDF5")
    draw_arrow(50, 43.5, 50, 38.5)

    # 6. Group-Aware Split
    draw_box(20, 33.5, 60, 5.0, "6. Group-Aware Partitioning (Zero-Leakage Splitting)", 
             "Partisi Berbasis Hash Konfigurasi Dasar (0% Topology Overlap Antara KB dan Test Set)", c_amber, "#FFFBEB")

    # Branching arrows
    draw_arrow(36, 33.5, 26, 26.5, "18 Hashes")
    draw_arrow(64, 33.5, 74, 26.5, "27 Hashes")

    # 7. Two Partitions
    # Left: Knowledge Base
    draw_box(6, 17.5, 40, 9.0, "Knowledge Base Partition\n(N = 24 Kasus / 37.5%)", 
             "• Indeks Global Knowledge Graph\n• Korpus Dokumen Vector RAG (FAISS)\n• Strictly Isolated from Test Queries", c_indigo, "#EEF2FF")

    # Right: Evaluation Benchmark
    draw_box(54, 17.5, 40, 9.0, "Evaluation Benchmark Partition\n(N = 40 Test Cases / 62.5%)", 
             "• Model A: Base LLM Only (Qwen3-4B)\n• Model B: Conventional Vector RAG\n• Model C: Proposed Multi-Hop Graph-RAG", c_teal, "#F0FDFA")

    # Arrow down to Evaluation & Statistics
    draw_arrow(26, 17.5, 40, 11.5)
    draw_arrow(74, 17.5, 60, 11.5)

    # 8. Evaluation & Statistics
    draw_box(10, 3.5, 80, 8.0, "7. Multi-Dimensional Performance Evaluation & Statistical Validation", 
             "Evaluasi: Root Cause Acc (75.0%), Solution Acc (75.0%), Causal Chain Edge Acc (45.0%), Hallucination (0.0%)\n"
             "Validasi Signifikansi: McNemar's Chi-Square Test (p < 0.05) & 10.000-Iteration Paired Bootstrap 95% CI", c_slate, "#F8FAFC")

    plt.tight_layout()
    fig_path = os.path.join(output_dir, "gambar_1_research_workflow.png")
    plt.savefig(fig_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Figure 1 saved to: {fig_path}")

# ==============================================================================
# FIGURE 2: SYSTEM ARCHITECTURE (Arsitektur Sistem / Framework Graph-RAG)
# ==============================================================================
def draw_figure_2():
    fig, ax = plt.subplots(figsize=(14, 11), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    c_blue = "#1D4ED8"
    c_teal = "#0D9488"
    c_indigo = "#4F46E5"
    c_amber = "#D97706"
    c_purple = "#7E22CE"
    c_slate = "#334155"

    # Title Banner
    ax.text(50, 97.5, "Gambar 2: Arsitektur Framework Graph-Based RAG untuk Diagnosa Jaringan", ha="center", va="center",
            fontsize=14.5, fontweight="bold", color="#0F172A")
    ax.text(50, 95.2, "(System Architecture: Parameter-Aware Multi-Hop Retrieval-Augmented Generation)", ha="center", va="center",
            fontsize=10, fontstyle="italic", color="#475569")

    def draw_card(x, y, w, h, title, items, border_c, bg_c):
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.5,rounding_size=1.0",
                           ec=border_c, fc=bg_c, lw=1.6, zorder=2)
        ax.add_patch(p)
        ax.text(x + w/2, y + h - 2.2, title, ha="center", va="center", fontsize=10, fontweight="bold", color=border_c, zorder=3)
        y_text = y + h - 5.0
        for item in items:
            ax.text(x + 1.8, y_text, item, ha="left", va="center", fontsize=8.2, color="#1E293B", zorder=3)
            y_text -= 2.6

    def draw_arrow(x1, y1, x2, y2, color="#475569", lw=1.5, style="Simple"):
        arrow = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=ArrowStyle(style, head_length=5, head_width=5, tail_width=1.2),
                                color=color, lw=lw, zorder=4)
        ax.add_patch(arrow)

    # 1. INPUT LAYER
    draw_card(4, 76, 26, 16, "1. Input Fault Scenario", [
        "• Faulty RouterOS Script (.rsc)",
        "• Observed Symptoms & Domain",
        "• Subsystem Category (e.g. IP/NAT)",
        "• Zero Ground Truth Exposure"
    ], c_blue, "#EFF6FF")

    # 2. ENTITY & QUERY LAYER
    draw_card(36, 76, 28, 16, "2. Entity & Feature Extraction", [
        "• CLI Command Parsing (/ip, /routing)",
        "• Parameter Tokens (mask, gateway, chain)",
        "• IP Addresses & Interface Matching",
        "• Structured Query Representation"
    ], c_teal, "#F0FDFA")

    draw_arrow(30, 84, 36, 84)

    # 3. KNOWLEDGE BASE REPOSITORY (Bottom Center)
    p_kb = FancyBboxPatch((36, 8), 28, 16, boxstyle="round,pad=0.6,rounding_size=1.2",
                          ec=c_amber, fc="#FFFBEB", lw=1.8, ls="--", zorder=2)
    ax.add_patch(p_kb)
    ax.text(50, 21.5, "Isolated Knowledge Base (N=24)", ha="center", va="center", fontsize=10, fontweight="bold", color=c_amber, zorder=3)
    ax.text(50, 18.0, "• Global Causal Knowledge Graph", ha="center", va="center", fontsize=8.2, color="#78350F", zorder=3)
    ax.text(50, 15.0, "• Dense Document Chunks (RouterOS)", ha="center", va="center", fontsize=8.2, color="#78350F", zorder=3)
    ax.text(50, 12.0, "• Zero Test-Case Graph Leakage", ha="center", va="center", fontsize=8.2, color="#78350F", zorder=3)

    # 4. DUAL RETRIEVAL LAYER (Middle)
    # Path A: Vector RAG
    draw_card(4, 45, 26, 24, "Path A: Vector Retrieval", [
        "• SentenceTransformer (MiniLM)",
        "• Dense Vector Embedding",
        "• FAISS FlatIP Search (Cosine)",
        "• Top-K Flat Text Chunks",
        "• Limitation: Missing Explicit",
        "  Multi-Hop State Transitions"
    ], "#64748B", "#F8FAFC")

    # Path B: Graph Retrieval
    draw_card(70, 45, 26, 24, "Path B: Graph-Based Retrieval", [
        "• Parameter-Aware Seed Match",
        "• Subsystem 8x8 Compatibility",
        "• Multi-Hop Traversal (k=1, 2, 3)",
        "• Causal Transition Extraction",
        "• Subgraph Causal Reranking",
        "• Budget-Constrained Triples"
    ], c_indigo, "#EEF2FF")

    # Arrows from Query to Retrievers
    draw_arrow(42, 76, 20, 69, color=c_slate)
    draw_arrow(58, 76, 80, 69, color=c_indigo)

    # Arrows from KB to Retrievers
    draw_arrow(36, 16, 20, 45, color=c_amber, style="Simple")
    draw_arrow(64, 16, 80, 45, color=c_amber, style="Simple")

    # 5. LLM REASONING ENGINE (Center)
    p_llm = FancyBboxPatch((34, 47), 32, 20, boxstyle="round,pad=0.6,rounding_size=1.2",
                           ec=c_purple, fc="#FAF5FF", lw=2.0, zorder=2)
    ax.add_patch(p_llm)
    ax.text(50, 64, "LLM Reasoning Engine", ha="center", va="center", fontsize=11, fontweight="bold", color=c_purple, zorder=3)
    ax.text(50, 60.5, "Qwen/Qwen3-4B-Instruct-2507", ha="center", va="center", fontsize=9.5, fontweight="semibold", color="#581C87", zorder=3)
    ax.text(50, 56.5, "• 4-Bit NF4 Quantization (Tesla T4)", ha="center", va="center", fontsize=8.2, color="#3B0764", zorder=3)
    ax.text(50, 53.5, "• Zero-Shot Evidence-First Prompt", ha="center", va="center", fontsize=8.2, color="#3B0764", zorder=3)
    ax.text(50, 50.5, "• Deterministic Decoding (temp=0.0)", ha="center", va="center", fontsize=8.2, color="#3B0764", zorder=3)

    # Retrieval into LLM
    draw_arrow(30, 57, 34, 57, color="#64748B")
    draw_arrow(70, 57, 66, 57, color=c_indigo)

    # 6. OUTPUT DIAGNOSIS (Bottom Center)
    draw_arrow(50, 47, 50, 36, color=c_purple)

    draw_card(18, 25, 64, 11, "Structured JSON Output & Diagnostic Payload", [
        "1. Evidence: Identified misconfigured parameters grounded in configuration and graph context",
        "2. Root Cause: Precise technical failure mechanism (e.g. broadcast truncation / route deactivation)",
        "3. Solution: Exact remediation RouterOS CLI command (/ip address set ...)",
        "4. Causal Chain: Explicit multi-hop reasoning sequence [Defect → State → Impact → Symptom]"
    ], c_teal, "#F0FDFA")

    plt.tight_layout()
    fig_path = os.path.join(output_dir, "gambar_2_framework_graph_rag.png")
    plt.savefig(fig_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Figure 2 saved to: {fig_path}")

# ==============================================================================
# FIGURE 3: CAUSAL KNOWLEDGE GRAPH EXAMPLE (Contoh Graph Multi-Hop)
# ==============================================================================
def draw_figure_3():
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 13), dpi=300)
    
    for ax in [ax1, ax2]:
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 50)
        ax.axis('off')

    # Color definitions
    c_blue = "#2563EB"
    c_indigo = "#4F46E5"
    c_rose = "#E11D48"
    c_amber = "#D97706"
    c_emerald = "#059669"

    def draw_node(ax, x, y, w, h, label, nodetype, color, bg):
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=0.8",
                           ec=color, fc=bg, lw=1.6, zorder=2)
        ax.add_patch(p)
        ax.text(x + w/2, y + h - 1.8, nodetype, ha="center", va="center", fontsize=7.5, fontweight="bold", color=color, zorder=3)
        ax.text(x + w/2, y + h/2 - 0.8, label, ha="center", va="center", fontsize=8.5, fontweight="semibold", color="#0F172A", zorder=3)

    def draw_edge(ax, x1, y1, x2, y2, rel, color="#475569", rad=0.0):
        connectionstyle = f"arc3,rad={rad}" if rad != 0.0 else "arc3,rad=0"
        arrow = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=ArrowStyle("Simple", head_length=5, head_width=5, tail_width=1.2),
                                connectionstyle=connectionstyle, color=color, lw=1.4, zorder=1)
        ax.add_patch(arrow)
        mid_x = (x1 + x2) / 2
        mid_y = (y1 + y2) / 2 + (1.8 if rad >= 0 else -1.8)
        ax.text(mid_x, mid_y, rel, ha="center", va="center", fontsize=7.5, fontweight="bold",
                color=color, bbox=dict(boxstyle="round,pad=0.2", fc="#FFFFFF", ec="none", alpha=0.85), zorder=4)

    # ----------------------------------------------------
    # PANEL A: Generic Ontological Metamodel (Multi-Hop)
    # ----------------------------------------------------
    ax1.text(50, 47, "Gambar 3A: Skema Ontologi Relasi Graf Kausal Jaringan (Generic Metamodel)",
             ha="center", va="center", fontsize=12, fontweight="bold", color="#0F172A")
    ax1.text(50, 44, "Struktur Rantai Kausalitas Multi-Hop (Defect → State Change → Propagation → Impact)",
             ha="center", va="center", fontsize=8.5, fontstyle="italic", color="#475569")

    # Metamodel Nodes
    draw_node(ax1, 2, 22, 16, 12, "Configuration\nParameter", "(:NetworkEntity)", c_blue, "#EFF6FF")
    draw_node(ax1, 26, 22, 16, 12, "Configuration\nDefect / Fault", "(:FaultMutation)", c_rose, "#FFF1F2")
    draw_node(ax1, 50, 22, 16, 12, "Subsystem\nState Failure", "(:StateDefect)", c_amber, "#FFFBEB")
    draw_node(ax1, 74, 22, 16, 12, "Intermediate\nImpact (Hop 2)", "(:Propagation)", c_indigo, "#EEF2FF")
    draw_node(ax1, 74, 3, 16, 12, "Observed Final\nSymptom (Hop 3)", "(:ObservedImpact)", c_rose, "#FFE4E6")
    draw_node(ax1, 26, 3, 16, 12, "Remediation\nCLI Command", "(:SolutionCLI)", c_emerald, "#ECFDF5")

    # Metamodel Edges
    draw_edge(ax1, 18, 28, 26, 28, "MUTATED_BY", c_rose)
    draw_edge(ax1, 42, 28, 50, 28, "TRIGGERS", c_amber)
    draw_edge(ax1, 66, 28, 74, 28, "PROPAGATES_TO", c_indigo)
    draw_edge(ax1, 82, 22, 82, 15, "LEADS_TO", c_rose)
    draw_edge(ax1, 42, 9, 26, 9, "CORRECTED_BY", c_emerald)
    draw_edge(ax1, 26, 9, 10, 22, "RESTORES", c_emerald, rad=0.2)

    # ----------------------------------------------------
    # PANEL B: Concrete Example Case (MTK_FI_0006 - 3-Hop)
    # ----------------------------------------------------
    ax2.text(50, 47, "Gambar 3B: Contoh Nyata Kasus Multi-Hop 3-Hop (Case ID: MTK_FI_0006)",
             ha="center", va="center", fontsize=12, fontweight="bold", color="#0F172A")
    ax2.text(50, 44, "Diagnosa Subnet Truncation: /ip address add address=192.168.88.1/30 interface=ether2",
             ha="center", va="center", fontsize=8.5, fontstyle="italic", color="#475569")

    # Concrete Nodes
    draw_node(ax2, 2, 24, 16, 12, "ether2 Subnet\n(192.168.88.1/24)", "(:Interface)", c_blue, "#EFF6FF")
    draw_node(ax2, 26, 24, 16, 12, "Mask Changed\nto /30 Prefix", "(:DefectMutation)", c_rose, "#FFF1F2")
    draw_node(ax2, 50, 24, 16, 12, "Broadcast Domain\nLimit: 2 Hosts (.1, .2)", "(:Hop 1: State)", c_amber, "#FFFBEB")
    draw_node(ax2, 74, 24, 16, 12, "Downstream Host\n(.3 - .254) Isolated", "(:Hop 2: Intermediate)", c_indigo, "#EEF2FF")
    draw_node(ax2, 74, 5, 16, 12, "Gateway ARP &\nInternet Loss", "(:Hop 3: Final Symptom)", c_rose, "#FFE4E6")
    draw_node(ax2, 26, 5, 16, 12, "/ip address set [..]\naddress=../24", "(:SolutionCLI)", c_emerald, "#ECFDF5")

    # Concrete Edges
    draw_edge(ax2, 18, 30, 26, 30, "MUTATED_TO", c_rose)
    draw_edge(ax2, 42, 30, 50, 30, "TRUNCATES", c_amber)
    draw_edge(ax2, 66, 30, 74, 30, "EXCLUDES", c_indigo)
    draw_edge(ax2, 82, 24, 82, 17, "PREVENTS_ARP", c_rose)
    draw_edge(ax2, 42, 11, 26, 11, "REVERSED_BY", c_emerald)
    draw_edge(ax2, 26, 11, 10, 24, "RESTORES_BROADCAST", c_emerald, rad=0.2)

    plt.tight_layout()
    fig_path = os.path.join(output_dir, "gambar_3_causal_graph_example.png")
    plt.savefig(fig_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Figure 3 saved to: {fig_path}")

if __name__ == "__main__":
    print("Generating 3 publication-quality figures at 300 DPI...")
    draw_figure_1()
    draw_figure_2()
    draw_figure_3()
    print("ALL 3 FIGURES GENERATED SUCCESSFULLY!")
