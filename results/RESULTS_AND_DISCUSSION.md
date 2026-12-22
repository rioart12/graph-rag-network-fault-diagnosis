# Results and Discussion (Manuscript Ready)

## 1. Overall Diagnostic Performance Comparison

The experimental evaluation was conducted on an expanded benchmark of $N=40$ MikroTik fault cases originating from 27 disjoint base configuration groups, ensuring zero data leakage from the training graph knowledge base ($N=24$ cases from 18 distinct configuration groups).

Table 3 summarizes the comparative performance of the three evaluated approaches under greedy decoding (`do_sample=False`) using base `Qwen3-4B-Instruct-2507`:

| Model / Pipeline | Root Cause Accuracy | Solution CLI Accuracy | Causal Chain Edge Acc | Evidence Grounding | Observed Hallucination | Mean Latency (s) |
|---|---|---|---|---|---|---|
| **Model A (LLM Only)** | 27.5% | 27.5% | 5.0% | 80.0% | 25.0% | 30.22 s |
| **Model B (Vector RAG)** | 52.5% | 60.0% | 5.0% | 95.0% | 0.0% | 25.14 s |
| **Model C (Graph-RAG v4.2.1)** | **75.0%** | **75.0%** | **45.0%** | **97.5%** | **0.0%** | **24.12 s** |

### Statistical Significance (McNemar's Paired Test & Bootstrap 95% CI)
- **Graph-RAG vs. LLM Only:** The improvements in Root Cause accuracy (+47.5 pp, $p = 0.00018$, 95% CI $[+30.0\%, +62.5\%]$), Solution accuracy (+47.5 pp, $p = 0.00018$, 95% CI $[+30.0\%, +62.5\%]$), and Causal Chain Edge accuracy (+40.0 pp, $p < 0.00001$, 95% CI $[+27.5\%, +52.5\%]$) are **statistically significant at $\alpha = 0.05$**.
- **Graph-RAG vs. Vector RAG:** The improvement in Root Cause accuracy (+22.5 pp, $p = 0.04329$, 95% CI $[+5.0\%, +40.0\%]$) and Causal Chain Edge accuracy (+40.0 pp, $p < 0.00001$, 95% CI $[+27.5\%, +52.5\%]$) are **statistically significant at $\alpha = 0.05$**. For Solution CLI accuracy (+15.0 pp, $p = 0.18144$, 95% CI $[-2.5\%, +32.5\%]$), the difference indicates positive trendline improvement but does not achieve statistical significance at $\alpha = 0.05$.

## 2. Multi-Hop Reasoning Scaling by Hop Complexity

Evaluating diagnostic accuracy stratified by hop count ($2$-hop vs. $3$-hop cases) reveals the distinct mechanistic advantage of graph-structured retrieval:
- In **2-Hop Cases ($N=31$)**, Vector RAG achieves 54.8% Root Cause and 61.3% Solution accuracy, but only 6.5% Causal Chain accuracy due to unstructured document chunk retrieval. Graph-RAG achieves 77.4% Root Cause, 77.4% Solution, and 48.4% Causal Chain accuracy.
- In **3-Hop Cases ($N=9$)**, conventional Vector RAG degrades to 44.4% Root Cause and 0.0% Causal Chain accuracy. In contrast, Graph-RAG maintains 66.7% Root Cause and 33.3% Causal Chain accuracy, demonstrating superior multi-hop reasoning retention.

## 3. Controlled Ablation Findings

The 4-stage retrieval component ablation proves that performance gains stem directly from graph-structured causal traversal rather than mere context addition:
1. **Unweighted Token Graph Retrieval** achieves 55.0% Root Cause and 22.5% Causal Chain accuracy.
2. **Hard Subsystem Filtering** raises Root Cause accuracy to 62.5% and Causal Chain accuracy to 30.0% by eliminating cross-domain semantic noise.
3. **Parameter-Aware Weighting** elevates Root Cause accuracy to 70.0% and Causal Chain accuracy to 37.5% by prioritizing exact CLI parameter assignments (e.g. `distance=255`, `max-limit=8k/8k`).
4. **Full v4.2.1 (Domain Compatibility Matrix + Causal Path Reranking)** achieves peak performance (75.0% Root Cause, 45.0% Causal Chain accuracy) by enabling valid cross-subsystem causal reasoning (e.g. Routing $\to$ ARP) while preserving strict path consistency.

## 4. Threats to Validity and Limitations

1. **Benchmark Scale ($N=40$):** While expanded from the $N=8$ pilot and statistically validated via McNemar's paired tests and 10,000 bootstrap iterations, the benchmark reflects a single vendor (MikroTik RouterOS).
2. **Deterministic Quantization:** Experiments evaluated `Qwen3-4B-Instruct-2507` under 4-bit NF4 zero-shot inference. Larger base models (7B/14B) or full-precision weights may alter baseline zero-shot capacity.
