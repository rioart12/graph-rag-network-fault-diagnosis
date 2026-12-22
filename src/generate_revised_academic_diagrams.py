import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, ArrowStyle, Rectangle
import numpy as np
import os
import shutil

# Set academic publication typography
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['DejaVu Serif', 'Times New Roman', 'Liberation Serif', 'serif']
plt.rcParams['mathtext.fontset'] = 'cm'

output_dir = os.path.join("results", "figures")
art_dir = r"C:\Users\MyBook Hype AMD\.gemini\antigravity\brain\eaa5a0fc-2b54-49c3-b313-8cdd77f97170"
os.makedirs(output_dir, exist_ok=True)

c_navy = "#1A365D"       # Deep Navy (Titles & Headers)
c_slate = "#2D3748"      # Slate Text
c_border = "#4A5568"     # Crisp Border
c_line = "#2D3748"       # Arrows & Connections
c_bg_box = "#FFFFFF"     # White
c_bg_subtle = "#F8FAFC"  # Light clean gray

# ==============================================================================
# 1. REVISED FIGURE 1: RESEARCH WORKFLOW
# ==============================================================================
def draw_revised_figure_1():
    fig, ax = plt.subplots(figsize=(9.5, 13), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    def draw_box(x, y, w, h, title, subtitle="", is_hl=False):
        rect = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.2,rounding_size=0.4",
                              ec=c_border, fc=c_bg_subtle if is_hl else c_bg_box, lw=1.2, zorder=2)
        ax.add_patch(rect)
        if subtitle:
            ax.text(x + w/2, y + h*0.62, title, ha="center", va="center", fontsize=10.5, fontweight="bold", color=c_navy, zorder=3)
            ax.text(x + w/2, y + h*0.28, subtitle, ha="center", va="center", fontsize=8.6, color=c_slate, zorder=3)
        else:
            ax.text(x + w/2, y + h/2, title, ha="center", va="center", fontsize=10.0, fontweight="bold", color=c_navy, zorder=3)

    def draw_arrow(x1, y1, x2, y2):
        arrow = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=ArrowStyle("->", head_length=4.5, head_width=3.5),
                                color=c_line, lw=1.3, zorder=3)
        ax.add_patch(arrow)

    # Workflow Steps
    # Step 1: Raw Acquisition
    draw_box(18, 89.5, 64, 7.0, "Dataset Acquisition & Screening", "Raw MikroTik Repository Corpus (N = 62,581 Files)")
    draw_arrow(50, 89.5, 50, 83.0)

    # Step 2: 4-Stage Cleaning
    draw_box(14, 75.0, 72, 8.0, "Deterministic 4-Stage Data Cleaning & Validation", 
             "Stage 1: Empty (12,459) | Stage 2: Trivial (<15B) | Stage 3: Non-Config (48,012) | Stage 4: Syntax")
    draw_arrow(50, 75.0, 50, 68.5)

    # Step 3: Clean Configurations
    draw_box(20, 61.5, 60, 7.0, "Curated RouterOS Configurations", "N = 340 Clean & Syntactically Verified Configurations")
    draw_arrow(50, 61.5, 50, 55.0)

    # Step 4: Controlled Semantic Fault Injection
    draw_box(12, 47.0, 76, 8.0, "Controlled Semantic Fault Injection & Causal Extraction",
             "12 Network Subsystems | Multi-Hop Causal Chains & Graph Generation")
    draw_arrow(50, 47.0, 50, 40.5)

    # Step 5: Benchmark Corpus
    draw_box(16, 33.5, 68, 7.0, "Validated Benchmark Corpus & Causal Graphs", 
             "N = 64 Fault Cases across 45 Unique Base Configuration Groups")
    draw_arrow(50, 33.5, 50, 27.0)

    # Step 6: Group-Aware Partitioning
    draw_box(20, 20.0, 60, 7.0, "Group-Aware Dataset Partitioning", "0% Base Topology Overlap (Strict Zero-Leakage Splitting)")

    # Branching Lines & Arrows to Partitions
    ax.plot([35, 24, 24], [20.0, 15.5, 12.0], color=c_line, lw=1.3, zorder=2)
    draw_arrow(24, 12.0, 24, 9.5)

    ax.plot([65, 76, 76], [20.0, 15.5, 12.0], color=c_line, lw=1.3, zorder=2)
    draw_arrow(76, 12.0, 76, 9.5)

    # Step 7A: Knowledge Base Partition
    draw_box(5, 1.5, 38, 8.0, "Knowledge Base Partition\n(N = 24 Cases / 18 Groups)", 
             "• Global Directed Causal Graph\n• Dense Document Chunks (Vector RAG)", is_hl=True)

    # Step 7B: Evaluation Test Partition
    draw_box(57, 1.5, 38, 8.0, "Evaluation Test Partition\n(N = 40 Cases / 27 Groups)", 
             "• Model A: LLM Only (Qwen3-4B)\n• Model B: Vector RAG | Model C: Graph-RAG", is_hl=True)

    plt.tight_layout()
    fig_path = os.path.join(output_dir, "gambar_1_research_workflow.png")
    plt.savefig(fig_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Revised Figure 1 saved to: {fig_path}")


# ==============================================================================
# 2. REVISED FIGURE 2: COMPARATIVE FRAMEWORK ARCHITECTURE
# ==============================================================================
def draw_revised_figure_2():
    fig, ax = plt.subplots(figsize=(11.5, 14), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    def draw_container(x, y, w, h, label):
        rect = Rectangle((x, y), w, h, ec="#CBD5E0", fc="#F8FAFC", lw=1.0, ls="--", zorder=1)
        ax.add_patch(rect)
        ax.text(x + 2, y + h - 2.5, label, fontsize=8.5, fontweight="bold", color="#718096", zorder=2)

    def draw_block(x, y, w, h, title, subtitle="", is_hl=False):
        rect = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.2,rounding_size=0.3",
                              ec=c_border, fc="#FFFFFF" if not is_hl else "#F1F5F9", lw=1.2, zorder=3)
        ax.add_patch(rect)
        if subtitle:
            ax.text(x + w/2, y + h*0.62, title, ha="center", va="center", fontsize=9.2, fontweight="bold", color=c_navy, zorder=4)
            ax.text(x + w/2, y + h*0.28, subtitle, ha="center", va="center", fontsize=7.8, color=c_slate, zorder=4)
        else:
            ax.text(x + w/2, y + h/2, title, ha="center", va="center", fontsize=9.0, fontweight="bold", color=c_navy, zorder=4)

    def draw_arrow(x1, y1, x2, y2, label=""):
        arrow = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=ArrowStyle("->", head_length=4, head_width=3),
                                color=c_line, lw=1.2, zorder=5)
        ax.add_patch(arrow)
        if label:
            ax.text((x1+x2)/2, (y1+y2)/2 + 1.2, label, ha="center", va="center", fontsize=7.2, color=c_slate,
                    bbox=dict(boxstyle="square,pad=0.1", fc="#FFFFFF", ec="none", alpha=0.9), zorder=6)

    # ----------------------------------------------------
    # TIER 1: INPUT & QUERY FORMATION
    # ----------------------------------------------------
    draw_container(4, 83, 92, 14, "TIER 1: INPUT & FEATURE EXTRACTION")
    draw_block(6, 85.0, 26, 9.5, "Faulty Configuration (.rsc)", "RouterOS CLI & Observed Symptoms")
    draw_block(37, 85.0, 26, 9.5, "Entity & Parameter Parser", "Subnet, Gateway, Rules, Interfaces")
    draw_block(68, 85.0, 26, 9.5, "Structured Query Formation", "Vector Query & Seed Entity Tokens")

    draw_arrow(32, 89.75, 37, 89.75)
    draw_arrow(63, 89.75, 68, 89.75)

    # ----------------------------------------------------
    # TIER 2: RETRIEVAL & ISOLATED KNOWLEDGE BASE
    # ----------------------------------------------------
    draw_container(4, 46, 92, 34, "TIER 2: DUAL-PATH RETRIEVAL & ISOLATED KNOWLEDGE BASE (N = 24)")

    # Left Branch: Path A (Vector RAG)
    draw_block(6, 64.5, 40, 12.0, "Path A: Vector Retrieval (Baseline)", 
               "SentenceTransformer (MiniLM) + FAISS FlatIP Index\nOutput: Top-k Unstructured Document Chunks")
    draw_block(6, 49.0, 40, 11.0, "Isolated Text Corpus (N = 24)", 
               "Dense Document Chunks (RouterOS Docs & Train Cases)\n[Zero-Leakage: Test Cases Excluded]", is_hl=True)
    draw_arrow(26, 60.0, 26, 64.5, "Text Chunks")

    # Right Branch: Path B (Graph-RAG)
    draw_block(54, 64.5, 40, 12.0, "Path B: Multi-Hop Graph Retrieval (Proposed)", 
               "Parameter Seed Matching + 8x8 Matrix Filter + BFS (k=1,2,3)\nOutput: Relevant Multi-Hop Causal Subgraph")
    draw_block(54, 49.0, 40, 11.0, "Isolated Causal Graph Store (N = 24)", 
               "Directed Causal Graph (Defect -> State -> Impact Triples)\n[Zero-Leakage: Test Subgraphs Excluded]", is_hl=True)
    draw_arrow(74, 60.0, 74, 64.5, "Causal Triples")

    # Query routing down to Retrievers & Direct LLM
    ax.plot([81, 81, 26, 26], [85.0, 80.5, 80.5, 76.5], color=c_line, lw=1.2, zorder=4)
    draw_arrow(26, 76.5, 26, 76.5)

    ax.plot([81, 81, 74, 74], [85.0, 80.5, 80.5, 76.5], color=c_line, lw=1.2, zorder=4)
    draw_arrow(74, 76.5, 74, 76.5)

    # ----------------------------------------------------
    # TIER 3: REASONING ENGINE (Center)
    # ----------------------------------------------------
    draw_container(4, 25, 92, 18, "TIER 3: LLM REASONING ENGINE & CONTEXT SYNTHESIS")
    draw_block(18, 27.5, 64, 13.0, "LLM Reasoning Engine (Qwen3-4B-Instruct-2507)", 
               "• 4-Bit NF4 Quantization (Tesla T4 Memory Optimization)\n"
               "• Evidence-First Prompt: [Retrieved Context + Faulty Scenario]\n"
               "• Greedy Deterministic Decoding (temperature = 0.0)")

    # Direct Path (Model A: LLM Only)
    ax.plot([19, 19, 24, 24], [85.0, 80.5, 80.5, 40.5], color="#718096", lw=1.1, ls=":", zorder=4)
    draw_arrow(24, 40.5, 24, 40.5, "Zero-Shot Direct (LLM Only)")

    # Vector RAG into LLM
    ax.plot([26, 26, 38, 38], [64.5, 44.0, 44.0, 40.5], color=c_line, lw=1.2, zorder=4)
    draw_arrow(38, 40.5, 38, 40.5, "Text Context")

    # Graph-RAG into LLM
    ax.plot([74, 74, 62, 62], [64.5, 44.0, 44.0, 40.5], color=c_line, lw=1.2, zorder=4)
    draw_arrow(62, 40.5, 62, 40.5, "Causal Graph Evidence")

    # ----------------------------------------------------
    # TIER 4: STRUCTURED OUTPUT
    # ----------------------------------------------------
    draw_container(4, 3, 92, 19, "TIER 4: STRUCTURED DIAGNOSTIC OUTPUT (STRICT JSON SCHEMA)")
    draw_arrow(50, 27.5, 50, 19.5)

    draw_block(6, 5.5, 20.5, 11.0, "1. Evidence Grounding", "Identified misconfigured\nparameters in config")
    draw_block(29, 5.5, 20.5, 11.0, "2. Root Cause", "Technical failure mechanism\n(e.g., subnet truncation)")
    draw_block(52, 5.5, 20.5, 11.0, "3. Remediation CLI", "Exact RouterOS corrective\nCLI solution command")
    draw_block(75, 5.5, 20.5, 11.0, "4. Multi-Hop Causal Chain", "Explicit causal sequence:\n[Defect -> State -> Impact]")

    plt.tight_layout()
    fig_path = os.path.join(output_dir, "gambar_2_framework_graph_rag.png")
    plt.savefig(fig_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Revised Figure 2 saved to: {fig_path}")


# ==============================================================================
# 3. REVISED FIGURE 3: CAUSAL KNOWLEDGE GRAPH (Exact Ground Truth Alignment)
# ==============================================================================
def draw_revised_figure_3():
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 13), dpi=300)
    
    for ax in [ax1, ax2]:
        ax.set_xlim(0, 100)
        ax.set_ylim(0, 50)
        ax.axis('off')

    def draw_node(ax, x, y, w, h, text_main, node_type=""):
        rect = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.2,rounding_size=0.5",
                              ec=c_border, fc="#FFFFFF", lw=1.3, zorder=3)
        ax.add_patch(rect)
        if node_type:
            ax.text(x + w/2, y + h - 1.8, node_type, ha="center", va="center", fontsize=7.2, fontweight="bold", color="#718096", zorder=4)
            ax.text(x + w/2, y + h/2 - 0.8, text_main, ha="center", va="center", fontsize=8.2, fontweight="bold", color=c_navy, zorder=4)
        else:
            ax.text(x + w/2, y + h/2, text_main, ha="center", va="center", fontsize=8.2, fontweight="bold", color=c_navy, zorder=4)

    def draw_edge(ax, x1, y1, x2, y2, rel_label, rad=0.0):
        conn = f"arc3,rad={rad}" if rad != 0 else "arc3,rad=0"
        arrow = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle=ArrowStyle("->", head_length=4, head_width=3),
                                connectionstyle=conn, color=c_line, lw=1.2, zorder=2)
        ax.add_patch(arrow)
        mid_x = (x1 + x2) / 2
        mid_y = (y1 + y2) / 2 + (2.0 if rad >= 0 else -2.0)
        ax.text(mid_x, mid_y, rel_label, ha="center", va="center", fontsize=7.2, fontstyle="italic",
                color=c_slate, bbox=dict(boxstyle="square,pad=0.15", fc="#FFFFFF", ec="none", alpha=0.9), zorder=5)

    # ----------------------------------------------------
    # PANEL A: Generic Metamodel (Ontological Schema)
    # ----------------------------------------------------
    ax1.text(2, 46, "(a) Generic Causal Ontological Metamodel (Multi-Hop Fault Schema)", fontsize=10.5, fontweight="bold", color=c_navy)

    draw_node(ax1, 2, 23, 16, 13, "Configuration\nParameter", ":NetworkEntity")
    draw_node(ax1, 26, 23, 16, 13, "Configuration\nDefect", ":FaultMutation")
    draw_node(ax1, 50, 23, 16, 13, "Subsystem State\nFailure", ":StateDefect")
    draw_node(ax1, 74, 23, 16, 13, "Intermediate Impact\n(Hop 2)", ":Propagation")
    draw_node(ax1, 74, 4, 16, 13, "Observed Symptom\n(Hop 3)", ":ObservedImpact")
    draw_node(ax1, 26, 4, 16, 13, "Remediation CLI\nCommand", ":SolutionCLI")

    draw_edge(ax1, 18, 29.5, 26, 29.5, "MUTATED_BY")
    draw_edge(ax1, 42, 29.5, 50, 29.5, "TRIGGERS")
    draw_edge(ax1, 66, 29.5, 74, 29.5, "PROPAGATES_TO")
    draw_edge(ax1, 82, 23, 82, 17, "LEADS_TO")
    draw_edge(ax1, 42, 10.5, 26, 10.5, "CORRECTED_BY")
    draw_edge(ax1, 26, 10.5, 10, 23, "RESTORES", rad=0.2)

    # ----------------------------------------------------
    # PANEL B: Exact Benchmark Ground Truth Instance (Case MTK_FI_0006)
    # ----------------------------------------------------
    ax2.text(2, 46, "(b) Concrete Causal Graph Instance (Case ID: MTK_FI_0006 — IP Addressing Subsystem)", fontsize=10.5, fontweight="bold", color=c_navy)

    # Nodes with EXACT strings from pilot_fault_dataset_v01.jsonl
    draw_node(ax2, 2, 25, 16, 13, "Subnet Mask\n192.168.50.0/24", ":Interface")
    draw_node(ax2, 26, 25, 16, 13, "Interface subnet mask\nnarrowed to /30", ":FaultMutation")
    draw_node(ax2, 50, 25, 16, 13, "Broadcast domain\ntruncated to 2 hosts", ":Hop1_StateDefect")
    draw_node(ax2, 74, 25, 16, 13, "Downstream client IP\nexcluded from subnet", ":Hop2_Propagation")
    draw_node(ax2, 74, 5, 16, 13, "Layer-3 gateway ARP\nresolution fails", ":Hop3_FinalImpact")
    draw_node(ax2, 26, 5, 16, 13, "Restore proper mask:\n/ip address set [..]", ":SolutionCLI")

    # Edges
    draw_edge(ax2, 18, 31.5, 26, 31.5, "MUTATED_TO")
    draw_edge(ax2, 42, 31.5, 50, 31.5, "LEADS_TO")
    draw_edge(ax2, 66, 31.5, 74, 31.5, "LEADS_TO")
    draw_edge(ax2, 82, 25, 82, 18, "LEADS_TO")
    draw_edge(ax2, 42, 11.5, 26, 11.5, "CAUSED_BY")
    draw_edge(ax2, 26, 11.5, 10, 25, "SOLVED_BY", rad=0.2)

    plt.tight_layout()
    fig_path = os.path.join(output_dir, "gambar_3_causal_graph_example.png")
    plt.savefig(fig_path, dpi=300, bbox_inches="tight")
    plt.close()
    print(f"Revised Figure 3 saved to: {fig_path}")

if __name__ == "__main__":
    draw_revised_figure_1()
    draw_revised_figure_2()
    draw_revised_figure_3()

    # Sync to artifacts directory
    for f in ["gambar_1_research_workflow.png", "gambar_2_framework_graph_rag.png", "gambar_3_causal_graph_example.png"]:
        src = os.path.join(output_dir, f)
        dst = os.path.join(art_dir, f)
        shutil.copy2(src, dst)
        print(f"Synced {f} -> {dst}")
    print("ALL REVISED FIGURES GENERATED & SYNCED!")
