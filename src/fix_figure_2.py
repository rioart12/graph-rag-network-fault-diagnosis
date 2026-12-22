import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, ArrowStyle
import numpy as np
import os
import shutil

plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['font.sans-serif'] = ['DejaVu Sans', 'Arial', 'Helvetica']

output_dir = os.path.join("results", "figures")
art_dir = r"C:\Users\MyBook Hype AMD\.gemini\antigravity\brain\eaa5a0fc-2b54-49c3-b313-8cdd77f97170"
os.makedirs(output_dir, exist_ok=True)

def draw_figure_2_fixed():
    fig, ax = plt.subplots(figsize=(15, 17), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    # Color Palette (Scientific Publication)
    c_blue = "#1E40AF"      # Dark Blue
    c_teal = "#0F766E"      # Teal
    c_indigo = "#4338CA"    # Indigo
    c_purple = "#6B21A8"    # Purple
    c_amber = "#B45309"     # Amber
    c_emerald = "#047857"   # Emerald
    c_slate = "#334155"     # Slate
    c_rose = "#E11D48"      # Rose

    def draw_card(x, y, w, h, title, items, border_c, bg_c, title_c=None, title_size=10.5):
        if title_c is None:
            title_c = border_c
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.5,rounding_size=1.0",
                           ec=border_c, fc=bg_c, lw=1.8, zorder=2)
        ax.add_patch(p)
        ax.text(x + w/2, y + h - 2.4, title, ha="center", va="center", fontsize=title_size, fontweight="bold", color=title_c, zorder=3)
        y_text = y + h - 5.2
        for item in items:
            ax.text(x + 2.0, y_text, item, ha="left", va="center", fontsize=8.6, color="#1E293B", zorder=3)
            y_text -= 2.6

    def draw_arrow(x1, y1, x2, y2, color="#475569", lw=1.6, label="", label_pos=0.5, label_offset=(0, 0)):
        arrow = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=ArrowStyle("Simple", head_length=5.5, head_width=5.5, tail_width=1.3),
                                color=color, lw=lw, zorder=4)
        ax.add_patch(arrow)
        if label:
            lx = x1 + (x2 - x1) * label_pos + label_offset[0]
            ly = y1 + (y2 - y1) * label_pos + label_offset[1]
            ax.text(lx, ly, label, fontsize=8.0, fontweight="bold", color=color,
                    bbox=dict(boxstyle="round,pad=0.2", fc="#FFFFFF", ec=color, lw=0.8, alpha=0.9), zorder=5)

    # ----------------------------------------------------
    # HEADER BANNER
    # ----------------------------------------------------
    ax.text(50, 97.8, "Gambar 2: Arsitektur Framework Graph-Based RAG untuk Diagnosa Jaringan", ha="center", va="center",
            fontsize=15, fontweight="bold", color="#0F172A")
    ax.text(50, 95.8, "(System Architecture: Parameter-Aware Multi-Hop Retrieval-Augmented Generation)", ha="center", va="center",
            fontsize=10, fontstyle="italic", color="#475569")

    # ----------------------------------------------------
    # LAYER 1: INPUT & PREPROCESSING (Top)
    # ----------------------------------------------------
    draw_card(4, 82.5, 27, 10.5, "1. Input Fault Scenario", [
        "• Faulty RouterOS Script (.rsc)",
        "• Observed Symptoms & Subsystem",
        "• Zero Ground Truth Exposure"
    ], c_blue, "#EFF6FF")

    draw_card(36.5, 82.5, 27, 10.5, "2. Entity & Token Extraction", [
        "• Parameter & Value Parsing",
        "• IP Subnets, Gateways, Interfaces",
        "• Filter Rules, Chains, Actions"
    ], c_teal, "#F0FDFA")

    draw_card(69, 82.5, 27, 10.5, "3. Query Formation", [
        "• Subsystem Query Vector",
        "• Seed Entity Identification",
        "• Structured Diagnostic Query"
    ], c_indigo, "#EEF2FF")

    draw_arrow(31, 87.7, 36.5, 87.7, color=c_slate)
    draw_arrow(63.5, 87.7, 69, 87.7, color=c_slate)

    # ----------------------------------------------------
    # LAYER 2: DUAL RETRIEVAL & KNOWLEDGE BASES
    # ----------------------------------------------------
    # Path A: Vector Retrieval (Left Column)
    draw_card(4, 57.5, 38, 19.5, "Path A: Conventional Vector Retrieval (Baseline)", [
        "• Dense Embedding: SentenceTransformer (all-MiniLM-L6-v2)",
        "• Similarity Index: FAISS FlatIP (Normalized Cosine)",
        "• Query: Concatenated Subsystem, Symptom & Config",
        "• Output: Top-K Unstructured Document Chunks",
        "• Inherent Limitation: Lacks explicit multi-hop causal",
        "  transition chains across interconnected subsystems"
    ], "#475569", "#F8FAFC", title_c="#334155")

    # Knowledge Base A (Below Vector RAG)
    draw_card(4, 42.5, 38, 11.5, "Isolated Vector Knowledge Store (N = 24)", [
        "• RouterOS RFC & Best-Practice Docs",
        "• 24 Training Case Symptom & Solution Records",
        "• Strict Zero-Leakage: Test Cases Excluded"
    ], c_amber, "#FFFBEB", title_c="#92400E")
    
    # Arrow from Vector KB up to Vector Retriever
    draw_arrow(23, 54.0, 23, 57.5, color=c_amber, label="Dense Chunks", label_pos=0.5, label_offset=(6, 0))

    # Path B: Graph Retrieval (Right Column)
    draw_card(58, 57.5, 38, 19.5, "Path B: Proposed Multi-Hop Graph Retrieval", [
        "• Parameter-Aware Seed Matching (Config Tokens → Nodes)",
        "• Subsystem 8x8 Domain Compatibility Matrix Filter",
        "• Multi-Hop Graph Traversal (BFS / Depth k = 1, 2, 3)",
        "• Causal Transition Extraction (Defect → State → Impact)",
        "• Causal Path Reranking & Budget-Constrained Subgraph",
        "• Output: Structured Causal Triples for Prompt Assembly"
    ], c_indigo, "#EEF2FF", title_c=c_indigo)

    # Knowledge Base B (Below Graph RAG)
    draw_card(58, 42.5, 38, 11.5, "Isolated Knowledge Graph KB (N = 24)", [
        "• Global Multi-Hop Causal Directed Graph",
        "• Entity Nodes (:Interface, :IPAddress, :StateDefect)",
        "• Strict Zero-Leakage: Test Subgraphs Excluded"
    ], c_amber, "#FFFBEB", title_c="#92400E")

    # Arrow from Graph KB up to Graph Retriever
    draw_arrow(77, 54.0, 77, 57.5, color=c_amber, label="Graph Triples", label_pos=0.5, label_offset=(6, 0))

    # Arrows from Query Formation down to Path A and Path B
    draw_arrow(73, 82.5, 23, 77.0, color=c_slate, label="Text Query", label_pos=0.35, label_offset=(-4, 1.5))
    draw_arrow(82.5, 82.5, 77, 77.0, color=c_indigo, label="Seed Entities", label_pos=0.5, label_offset=(6, 0))

    # ----------------------------------------------------
    # LAYER 3: LLM REASONING ENGINE (Center)
    # ----------------------------------------------------
    p_llm = FancyBboxPatch((16, 23.5), 68, 14.5, boxstyle="round,pad=0.6,rounding_size=1.2",
                           ec=c_purple, fc="#FAF5FF", lw=2.2, zorder=2)
    ax.add_patch(p_llm)
    ax.text(50, 35.8, "LLM Reasoning Engine & Diagnostic Synthesis", ha="center", va="center",
            fontsize=12, fontweight="bold", color=c_purple, zorder=3)
    ax.text(50, 33.2, "Model: Qwen/Qwen3-4B-Instruct-2507 (Base Zero-Shot Inference)", ha="center", va="center",
            fontsize=10, fontweight="semibold", color="#581C87", zorder=3)
    
    llm_details = [
        "• 4-Bit NF4 Quantization (Tesla T4 GPU, 14.56 GB VRAM Memory Optimization)",
        "• Evidence-First Prompt: [Retrieved Evidence + Scenario Context + Faulty Config]",
        "• Deterministic Greedy Decoding (do_sample=False, temperature=0.0, max_new_tokens=512)",
        "• Strict JSON Schema Enforcement & Decoupled Format Error Handling"
    ]
    y_llm = 30.5
    for item in llm_details:
        ax.text(19, y_llm, item, ha="left", va="center", fontsize=8.6, color="#3B0764", zorder=3)
        y_llm -= 2.3

    # Arrows from Retrievers into LLM Reasoning Engine
    draw_arrow(23, 57.5, 34, 38.0, color=c_slate, label="Flat Context", label_pos=0.4, label_offset=(-5, 0))
    draw_arrow(77, 57.5, 66, 38.0, color=c_indigo, label="Causal Subgraph Evidence", label_pos=0.4, label_offset=(9, 0))

    # ----------------------------------------------------
    # LAYER 4: STRUCTURED DIAGNOSTIC OUTPUT (Bottom)
    # ----------------------------------------------------
    draw_arrow(50, 23.5, 50, 18.0, color=c_purple, lw=2.0)

    p_out = FancyBboxPatch((4, 2.5), 92, 15.5, boxstyle="round,pad=0.6,rounding_size=1.2",
                           ec=c_emerald, fc="#F0FDF4", lw=2.0, zorder=2)
    ax.add_patch(p_out)
    ax.text(50, 16.2, "Structured Network Fault Diagnosis Payload (Strict JSON Schema)", ha="center", va="center",
            fontsize=11.5, fontweight="bold", color=c_emerald, zorder=3)

    out_cards = [
        ("1. Evidence Grounding", "Key configuration tokens and parameters mapped directly to retrieved evidence and scenario.", c_blue, "#EFF6FF", 6, 4.0, 20.5, 9.5),
        ("2. Root Cause Identification", "Precise technical explanation of the failure mechanism (e.g. subnet broadcast truncation).", c_rose, "#FFF1F2", 28.5, 4.0, 20.5, 9.5),
        ("3. Remediation CLI Solution", "Exact RouterOS corrective command (e.g. /ip address set [find ..] address=../24).", c_emerald, "#ECFDF5", 51, 4.0, 20.5, 9.5),
        ("4. Multi-Hop Causal Chain", "Explicit directed reasoning path: [Defect Mutation → State Defect → Impact → Symptom].", c_indigo, "#EEF2FF", 73.5, 4.0, 20.5, 9.5),
    ]

    for title, desc, col, bg, ox, oy, ow, oh in out_cards:
        p_sub = FancyBboxPatch((ox, oy), ow, oh, boxstyle="round,pad=0.3,rounding_size=0.6",
                               ec=col, fc=bg, lw=1.2, zorder=3)
        ax.add_patch(p_sub)
        ax.text(ox + ow/2, oy + oh - 1.8, title, ha="center", va="center", fontsize=8.0, fontweight="bold", color=col, zorder=4)
        
        words = desc.split()
        lines = []
        cur_line = []
        for w in words:
            cur_line.append(w)
            if len(" ".join(cur_line)) > 24:
                lines.append(" ".join(cur_line))
                cur_line = []
        if cur_line:
            lines.append(" ".join(cur_line))
            
        y_d = oy + oh - 4.0
        for l in lines[:4]:
            ax.text(ox + ow/2, y_d, l, ha="center", va="center", fontsize=7.2, color="#334155", zorder=4)
            y_d -= 1.8

    plt.tight_layout()
    fig_path = os.path.join(output_dir, "gambar_2_framework_graph_rag.png")
    plt.savefig(fig_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Fixed Figure 2 saved to: {fig_path}")

    dst_art = os.path.join(art_dir, "gambar_2_framework_graph_rag.png")
    shutil.copy2(fig_path, dst_art)
    print(f"Copied fixed Figure 2 to artifact dir: {dst_art}")

if __name__ == "__main__":
    draw_figure_2_fixed()
