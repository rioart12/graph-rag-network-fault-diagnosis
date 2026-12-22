import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, ArrowStyle, Rectangle, Circle, Ellipse
import numpy as np
import os
import shutil

# Set publication standard typography
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['DejaVu Serif', 'Times New Roman', 'Liberation Serif', 'serif']
plt.rcParams['mathtext.fontset'] = 'cm'
plt.rcParams['figure.autolayout'] = False

output_dir = os.path.join("results", "figures")
art_dir = r"C:\Users\MyBook Hype AMD\.gemini\antigravity\brain\eaa5a0fc-2b54-49c3-b313-8cdd77f97170"
os.makedirs(output_dir, exist_ok=True)

# ==============================================================================
# 1. NATURAL ACADEMIC FIGURE 1: RESEARCH WORKFLOW (IEEE/Elsevier Standard)
# ==============================================================================
def generate_natural_figure_1():
    fig, ax = plt.subplots(figsize=(10, 14), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    # Formal Academic Colors
    c_main = "#1A365D"       # Deep Navy
    c_sub = "#2D3748"        # Slate Gray
    c_box_bg = "#FFFFFF"     # Pure White
    c_accent_bg = "#F7FAFC"  # Very light gray
    c_hl_bg = "#EDF2F7"      # Subtle cool gray
    c_border = "#4A5568"     # Crisp 1px border
    c_line = "#2D3748"

    def draw_proc_box(x, y, w, h, text_main, text_sub="", is_split=False):
        rect = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.2,rounding_size=0.4",
                              ec=c_border, fc=c_accent_bg if not is_split else c_hl_bg, lw=1.2, zorder=2)
        ax.add_patch(rect)
        if text_sub:
            ax.text(x + w/2, y + h*0.62, text_main, ha="center", va="center", fontsize=10, fontweight="bold", color=c_main, zorder=3)
            ax.text(x + w/2, y + h*0.28, text_sub, ha="center", va="center", fontsize=8.2, color=c_sub, zorder=3)
        else:
            ax.text(x + w/2, y + h/2, text_main, ha="center", va="center", fontsize=9.5, fontweight="bold", color=c_main, zorder=3)

    def draw_ortho_arrow(x1, y1, x2, y2, label=""):
        arrow = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=ArrowStyle("->", head_length=4, head_width=3),
                                color=c_line, lw=1.2, zorder=3)
        ax.add_patch(arrow)
        if label:
            ax.text((x1+x2)/2 + 2, (y1+y2)/2, label, fontsize=7.8, color=c_sub, fontstyle="italic")

    # Workflow Steps
    # Step 1: Raw Acquisition
    draw_proc_box(20, 91, 60, 6.0, "Dataset Acquisition & Screening", "Raw MikroTik Repositories (N = 62,581 Files)")
    draw_ortho_arrow(50, 91, 50, 84)

    # Step 2: 4-Stage Cleaning
    draw_proc_box(15, 76.5, 70, 7.5, "Deterministic 4-Stage Data Cleaning", 
                  "Empty (12,459) | Trivial Length (639) | Non-Config Assets (48,012) | Syntax & Entity Extraction")
    draw_ortho_arrow(50, 76.5, 50, 69.5)

    # Step 3: Clean Configs
    draw_proc_box(22, 63.5, 56, 6.0, "Curated RouterOS Configurations", "N = 340 Unique Verified Network Configurations")
    draw_ortho_arrow(50, 63.5, 50, 56.5)

    # Step 4: Controlled Fault Injection
    draw_proc_box(15, 49.0, 70, 7.5, "Controlled Semantic Fault Injection & Knowledge Graph Extraction",
                  "12 Network Subsystems | Ground Truth Triples: Defect -> State Failure -> Causal Chain")
    draw_ortho_arrow(50, 49.0, 50, 42.0)

    # Step 5: Validated Benchmark
    draw_proc_box(18, 36.0, 64, 6.0, "Validated Benchmark Corpus & Causal Graphs", 
                  "N = 64 Fault Cases | 45 Base Configuration Groups (9-Dimension Semantic Audit)")
    draw_ortho_arrow(50, 36.0, 50, 29.0)

    # Step 6: Group-Aware Partitioning Box
    draw_proc_box(22, 23.0, 56, 6.0, "Group-Aware Dataset Partitioning", "0% Base Topology Overlap (Zero Data Leakage)")

    # Branching arrows
    # Left Branch: KB
    ax.plot([36, 25, 25], [23.0, 20.0, 16.5], color=c_line, lw=1.2, zorder=2)
    draw_ortho_arrow(25, 16.5, 25, 14.5)
    
    # Right Branch: Test
    ax.plot([64, 75, 75], [23.0, 20.0, 16.5], color=c_line, lw=1.2, zorder=2)
    draw_ortho_arrow(75, 16.5, 75, 14.5)

    # Step 7A: Knowledge Base
    draw_proc_box(6, 6.0, 38, 8.5, "Knowledge Base Partition\n(N = 24 Cases / 18 Groups)", 
                  "• Global Causal Knowledge Graph\n• Dense Document Chunks (Vector RAG)", is_split=True)

    # Step 7B: Test Set
    draw_proc_box(56, 6.0, 38, 8.5, "Evaluation Benchmark\n(N = 40 Cases / 27 Groups)", 
                  "• Model A: LLM Only (Qwen3-4B)\n• Model B: Vector RAG | Model C: Graph-RAG", is_split=True)

    # Footer note
    ax.text(50, 1.5, "Statistical Validation: McNemar's Chi-Square Test & 10,000-Iteration Paired Bootstrap (95% CI)",
            ha="center", va="center", fontsize=8.0, color=c_sub, fontstyle="italic")

    plt.tight_layout()
    fig_path = os.path.join(output_dir, "gambar_1_research_workflow.png")
    plt.savefig(fig_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Natural Figure 1 saved to: {fig_path}")


# ==============================================================================
# 2. NATURAL ACADEMIC FIGURE 2: SYSTEM ARCHITECTURE (Layered Block Diagram)
# ==============================================================================
def generate_natural_figure_2():
    fig, ax = plt.subplots(figsize=(11, 14), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    c_main = "#1A365D"       # Navy
    c_sub = "#2D3748"        # Dark Gray
    c_border = "#4A5568"     # Crisp Border
    c_box_bg = "#FFFFFF"     # White
    c_layer_bg = "#F8FAFC"   # Subtle Layer BG
    c_line = "#2D3748"

    def draw_container(x, y, w, h, label):
        rect = Rectangle((x, y), w, h, ec="#CBD5E0", fc=c_layer_bg, lw=1.0, ls="--", zorder=1)
        ax.add_patch(rect)
        ax.text(x + 2, y + h - 2.5, label, fontsize=8.5, fontweight="bold", color="#718096", zorder=2)

    def draw_block(x, y, w, h, title, subtitle=""):
        rect = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.2,rounding_size=0.3",
                              ec=c_border, fc=c_box_bg, lw=1.2, zorder=3)
        ax.add_patch(rect)
        if subtitle:
            ax.text(x + w/2, y + h*0.62, title, ha="center", va="center", fontsize=9.2, fontweight="bold", color=c_main, zorder=4)
            ax.text(x + w/2, y + h*0.28, subtitle, ha="center", va="center", fontsize=7.8, color=c_sub, zorder=4)
        else:
            ax.text(x + w/2, y + h/2, title, ha="center", va="center", fontsize=9.0, fontweight="bold", color=c_main, zorder=4)

    def draw_arrow(x1, y1, x2, y2, label=""):
        arrow = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=ArrowStyle("->", head_length=4, head_width=3),
                                color=c_line, lw=1.2, zorder=5)
        ax.add_patch(arrow)
        if label:
            ax.text((x1+x2)/2, (y1+y2)/2 + 1.2, label, ha="center", va="center", fontsize=7.2, color=c_sub,
                    bbox=dict(boxstyle="square,pad=0.1", fc="#FFFFFF", ec="none", alpha=0.9), zorder=6)

    # ----------------------------------------------------
    # TIER 1: INGESTION & QUERY FORMATION
    # ----------------------------------------------------
    draw_container(4, 82, 92, 15, "TIER 1: INPUT & FEATURE EXTRACTION")
    draw_block(6, 84.5, 26, 9.5, "Faulty Configuration (.rsc)", "RouterOS CLI & Observed Symptoms")
    draw_block(37, 84.5, 26, 9.5, "Entity & Parameter Parser", "Subnet, Gateway, Rules, Interfaces")
    draw_block(68, 84.5, 26, 9.5, "Structured Query Formation", "Vector Query & Seed Entity Tokens")

    draw_arrow(32, 89.25, 37, 89.25)
    draw_arrow(63, 89.25, 68, 89.25)

    # ----------------------------------------------------
    # TIER 2: RETRIEVAL & KNOWLEDGE STORAGE
    # ----------------------------------------------------
    draw_container(4, 46, 92, 33, "TIER 2: DUAL-PATH RETRIEVAL & ISOLATED KNOWLEDGE BASE")
    
    # Left Branch: Vector RAG
    draw_block(6, 64, 40, 12, "Path A: Vector Retrieval (Baseline)", 
               "SentenceTransformer (MiniLM) + FAISS Index\nOutput: Top-k Unstructured Text Chunks")
    draw_block(6, 49, 40, 10.5, "Isolated Document Store (N = 24)", 
               "RouterOS Documentation & Training Case Records\n(Zero-Leakage: Test Cases Excluded)")
    draw_arrow(26, 59.5, 26, 64, "Dense Chunks")

    # Right Branch: Graph-RAG
    draw_block(54, 64, 40, 12, "Path B: Multi-Hop Graph Retrieval (Proposed)", 
               "Seed Matching + 8x8 Compatibility Filter + BFS Traversal (k=1,2,3)\nOutput: Budgeted Multi-Hop Causal Triples")
    draw_block(54, 49, 40, 10.5, "Isolated Knowledge Graph (N = 24)", 
               "Directed Causal Graph (Defect -> State -> Impact)\n(Zero-Leakage: Test Subgraphs Excluded)")
    draw_arrow(74, 59.5, 74, 64, "Causal Triples")

    # Arrows from Query to Retrievers
    ax.plot([81, 81, 26, 26], [84.5, 80.0, 80.0, 76.0], color=c_line, lw=1.2, zorder=4)
    draw_arrow(26, 76.0, 26, 76.0)
    
    ax.plot([81, 81, 74, 74], [84.5, 80.0, 80.0, 76.0], color=c_line, lw=1.2, zorder=4)
    draw_arrow(74, 76.0, 74, 76.0)

    # ----------------------------------------------------
    # TIER 3: LLM INFERENCE ENGINE
    # ----------------------------------------------------
    draw_container(4, 25, 92, 18, "TIER 3: REASONING ENGINE & CONTEXT INTEGRATION")
    draw_block(18, 27.5, 64, 13, "LLM Reasoning Engine (Qwen3-4B-Instruct-2507)", 
               "• 4-Bit NF4 Quantization (Tesla T4 Optimization)\n"
               "• Evidence-First Prompt Structure: [Evidence + Context + Config]\n"
               "• Deterministic Greedy Decoding (temperature = 0.0)")

    # Arrows from Retrievers to LLM Engine
    ax.plot([26, 26, 38, 38], [64, 43.5, 43.5, 40.5], color=c_line, lw=1.2, zorder=4)
    draw_arrow(38, 40.5, 38, 40.5, "Text Context")

    ax.plot([74, 74, 62, 62], [64, 43.5, 43.5, 40.5], color=c_line, lw=1.2, zorder=4)
    draw_arrow(62, 40.5, 62, 40.5, "Graph Triples")

    # ----------------------------------------------------
    # TIER 4: STRUCTURED OUTPUT
    # ----------------------------------------------------
    draw_container(4, 3, 92, 19, "TIER 4: STRUCTURED DIAGNOSTIC OUTPUT (STRICT JSON)")
    
    draw_arrow(50, 27.5, 50, 19.5)

    draw_block(6, 5.5, 20.5, 11, "1. Evidence Grounding", "Identified misconfigured\nparameters in config")
    draw_block(29, 5.5, 20.5, 11, "2. Root Cause", "Technical failure mechanism\n(e.g., subnet truncation)")
    draw_block(52, 5.5, 20.5, 11, "3. Solution CLI", "Exact RouterOS corrective\nCLI command")
    draw_block(75, 5.5, 20.5, 11, "4. Causal Chain", "Multi-hop path:\nDefect -> State -> Impact")

    plt.tight_layout()
    fig_path = os.path.join(output_dir, "gambar_2_framework_graph_rag.png")
    plt.savefig(fig_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Natural Figure 2 saved to: {fig_path}")


# ==============================================================================
# 3. NATURAL ACADEMIC FIGURE 3: CAUSAL KNOWLEDGE GRAPH (IEEE Graph Standard)
# ==============================================================================
def generate_natural_figure_3():
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 12), dpi=300)
    
    for ax in [ax1, ax2]:
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 48)
        ax.axis('off')

    c_navy = "#1A365D"
    c_dark = "#2D3748"
    c_border = "#4A5568"
    c_line = "#2D3748"

    def draw_graph_node(ax, x, y, w, h, text_main, node_type=""):
        rect = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.2,rounding_size=0.5",
                              ec=c_border, fc="#FFFFFF", lw=1.3, zorder=3)
        ax.add_patch(rect)
        if node_type:
            ax.text(x + w/2, y + h - 1.8, node_type, ha="center", va="center", fontsize=7.2, fontweight="bold", color="#718096", zorder=4)
            ax.text(x + w/2, y + h/2 - 0.8, text_main, ha="center", va="center", fontsize=8.5, fontweight="bold", color=c_navy, zorder=4)
        else:
            ax.text(x + w/2, y + h/2, text_main, ha="center", va="center", fontsize=8.5, fontweight="bold", color=c_navy, zorder=4)

    def draw_directed_edge(ax, x1, y1, x2, y2, rel_label, rad=0.0):
        conn = f"arc3,rad={rad}" if rad != 0 else "arc3,rad=0"
        arrow = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=ArrowStyle("->", head_length=4, head_width=3),
                                connectionstyle=conn, color=c_line, lw=1.2, zorder=2)
        ax.add_patch(arrow)
        mid_x = (x1 + x2) / 2
        mid_y = (y1 + y2) / 2 + (2.0 if rad >= 0 else -2.0)
        ax.text(mid_x, mid_y, rel_label, ha="center", va="center", fontsize=7.2, fontstyle="italic",
                color=c_dark, bbox=dict(boxstyle="square,pad=0.15", fc="#FFFFFF", ec="none", alpha=0.9), zorder=5)

    # ----------------------------------------------------
    # PANEL A: Generic Metamodel (Ontological Schema)
    # ----------------------------------------------------
    ax1.text(3, 44, "(a) Generic Causal Ontological Metamodel (Multi-Hop Fault Schema)", fontsize=10.5, fontweight="bold", color=c_navy)

    # Nodes
    draw_graph_node(ax1, 2, 22, 16, 12, "Configuration\nParameter", ":NetworkEntity")
    draw_graph_node(ax1, 26, 22, 16, 12, "Configuration\nDefect", ":FaultMutation")
    draw_graph_node(ax1, 50, 22, 16, 12, "Subsystem State\nFailure", ":StateDefect")
    draw_graph_node(ax1, 74, 22, 16, 12, "Intermediate Impact\n(Hop 2)", ":Propagation")
    draw_graph_node(ax1, 74, 4, 16, 12, "Observed Symptom\n(Hop 3)", ":ObservedImpact")
    draw_graph_node(ax1, 26, 4, 16, 12, "Remediation CLI\nCommand", ":SolutionCLI")

    # Edges
    draw_directed_edge(ax1, 18, 28, 26, 28, "MUTATED_BY")
    draw_directed_edge(ax1, 42, 28, 50, 28, "TRIGGERS")
    draw_directed_edge(ax1, 66, 28, 74, 28, "PROPAGATES_TO")
    draw_directed_edge(ax1, 82, 22, 82, 16, "LEADS_TO")
    draw_directed_edge(ax1, 42, 10, 26, 10, "CORRECTED_BY")
    draw_directed_edge(ax1, 26, 10, 10, 22, "RESTORES", rad=0.2)

    # ----------------------------------------------------
    # PANEL B: Instantiated Concrete Example (Case MTK_FI_0006)
    # ----------------------------------------------------
    ax2.text(3, 44, "(b) Concrete 3-Hop Causal Graph Instance (Case ID: MTK_FI_0006 — Subnet Truncation)", fontsize=10.5, fontweight="bold", color=c_navy)

    # Nodes
    draw_graph_node(ax2, 2, 24, 16, 12, "ether2 Subnet\n192.168.88.1/24", ":Interface")
    draw_graph_node(ax2, 26, 24, 16, 12, "Mask Changed\nto /30 Prefix", ":DefectMutation")
    draw_graph_node(ax2, 50, 24, 16, 12, "Broadcast Domain\nTruncated (2 Hosts)", ":Hop1_StateDefect")
    draw_graph_node(ax2, 74, 24, 16, 12, "Downstream Hosts\n(.3 - .254) Isolated", ":Hop2_Propagation")
    draw_graph_node(ax2, 74, 6, 16, 12, "Gateway ARP &\nInternet Failure", ":Hop3_ObservedImpact")
    draw_graph_node(ax2, 26, 6, 16, 12, "/ip address set [..]\naddress=../24", ":SolutionCLI")

    # Edges
    draw_directed_edge(ax2, 18, 30, 26, 30, "MUTATED_TO")
    draw_directed_edge(ax2, 42, 30, 50, 30, "TRUNCATES")
    draw_directed_edge(ax2, 66, 30, 74, 30, "EXCLUDES")
    draw_directed_edge(ax2, 82, 24, 82, 18, "PREVENTS_ARP")
    draw_directed_edge(ax2, 42, 12, 26, 12, "REVERSED_BY")
    draw_directed_edge(ax2, 26, 12, 10, 24, "RESTORES_MASK", rad=0.2)

    plt.tight_layout()
    fig_path = os.path.join(output_dir, "gambar_3_causal_graph_example.png")
    plt.savefig(fig_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Natural Figure 3 saved to: {fig_path}")

if __name__ == "__main__":
    generate_natural_figure_1()
    generate_natural_figure_2()
    generate_natural_figure_3()

    # Sync to artifacts
    for f in ["gambar_1_research_workflow.png", "gambar_2_framework_graph_rag.png", "gambar_3_causal_graph_example.png"]:
        src = os.path.join(output_dir, f)
        dst = os.path.join(art_dir, f)
        shutil.copy2(src, dst)
        print(f"Synced {f} -> {dst}")
    print("ALL NATURAL SCIENTIFIC FIGURES GENERATED & SYNCED!")
