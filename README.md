# ResearchIQ — Multimodal AI Research Paper Assistant

**ResearchIQ** is a grounded, multimodal RAG assistant for exploring, comparing, and synthesizing technical research papers with verifiable citations (`[PaperID, Page X, Fig/Table Y]`), figure/table reasoning, two-stage document pruning, and prompt-injection defense.

- **Selected Topic:** Topic 5 — NLP and Advanced Text Understanding *(Transformer architectures, long-context processing, information extraction, semantic understanding, text classification)*
- **Corpus:** 8 open-access experimental papers (2025–2026) sourced from **arXiv** and **ACL Anthology** (see `paper_catalogue.csv`; raw PDFs in `papers/*.pdf` are gitignored).

---

## System Architecture

```mermaid
flowchart TD
    A[8 Open-Access NLP PDFs] --> B[Entry Gate: validate_pdf<br/>Extension + %PDF Magic Bytes + 25MB Cap]
    B --> C[Layout-Aware Ingestion<br/>PyMuPDF Blocks + pdfplumber Tables + Figure PNGs]
    C --> D1[(Stage-1 paper_index<br/>1 Vector per PDF: Title + Abstract + Headings + Captions)]
    C --> D2[(Stage-2 chunk_index + BM25<br/>Text, Atomic Tables & Linked Figure Descriptions)]

    Q[User Query] --> R1[Stage-1 Paper Router<br/>Scores all 8 PDFs & Prunes Irrelevant Papers]
    R1 -->|0 Papers Pass| AB1[Early Abstention:<br/>Insufficient Evidence]
    R1 -->|Kept Paper IDs| R2[Stage-2 Filtered Hybrid Search<br/>ChromaDB Metadata Filter + BM25 + RRF]

    R2 --> G1[Middle Safety Gate: src/guardrails.py<br/>check_abstention + Regex Redaction + Salted XML Tags]
    G1 -->|Below Threshold| AB2[Abstain: Insufficient Evidence]
    G1 -->|Safe Sandboxed Context + Figure PNGs| VLM[Multimodal VLM Service<br/>Cited Q&A / Cross-Paper Compare / Synthesis & Gaps]
    VLM --> UI[Streamlit Web App<br/>Routing % Breakdown + Source Chunks + Rendered Figures]

    E[eval/eval_set.json<br/>15 Ground-Truth Qs] --> EV[eval/evaluate.py<br/>Recall@5, MRR, Citations, Abstention, Injection]
    EV --> UI
```

---

## Key Engineering Decisions & Trade-offs

1. **Two-Stage Hierarchical Retrieval (Coarse-to-Fine Paper Routing):**
   - *Why:* Avoids scanning every chunk across the entire corpus when a query only applies to a subset of PDFs (e.g., long-context Transformer papers vs. text classification papers).
   - *How:* Stage 1 searches a compact `paper_index` (1 profile vector per PDF containing Title + Abstract + Headings + Figure/Table Captions), prunes low-relevance PDFs below threshold (`0.35`), and passes only the surviving `paper_id`s into Stage 2 via ChromaDB metadata filtering (`where={"paper_id": {"$in": kept_ids}}`). If 0 papers pass, the system abstains early without calling the LLM.
   - *Trade-off:* Slightly favors recall in Stage 1 (`0.35` threshold) so relevant details in deep tables are not prematurely dropped, while explicit cross-paper comparisons bypass Stage 1 to filter directly on the selected papers.
2. **Hybrid Retrieval (Dense Embeddings + BM25 + RRF):**
   - Combines semantic vector search with exact keyword matching (`Table 6`, `PHA-180M`, `Tok./Iter`, `FEEDQ`) fused via Reciprocal Rank Fusion.
3. **Layout-Aware Multimodal Ingestion:**
   - Uses `PyMuPDF` sorted blocks for two-column reading order, `pdfplumber` for atomic Markdown tables, and page-rendered PNGs linked to extracted figure captions so the VLM inspects actual charts and architecture diagrams.
4. **Two-Layer Prompt-Injection Defense & Abstention (`src/guardrails.py`):**
   - Redacts known override instructions via regex and sandboxes all retrieved paper text inside randomized (salted) `<untrusted_paper_context_xxxxxx>` XML tags so hidden commands inside adversarial PDFs (`papers/adversarial_injection.pdf`) cannot hijack the model.

---

## Project Structure

```text
├── paper_catalogue.csv          # Metadata, source URLs & licenses for all 8 papers
├── .env.example                 # Safe placeholder environment variables
├── src/
│   ├── guardrails.py            # PDF validation, abstention gate & prompt-injection shield
│   ├── ingestion.py             # Layout-aware PDF, table & figure extraction (Group A)
│   ├── retriever.py             # Stage-1 Paper Router + Stage-2 Hybrid Search (Group A)
│   └── llm_service.py           # Multimodal VLM Q&A, Compare & Synthesis (Group A)
├── api.py                       # FastAPI backend endpoints (Group A)
├── app.py                       # Streamlit UI (Group B)
├── eval/
│   ├── eval_set.json            # 15 labelled ground-truth questions (all 5 categories)
│   ├── evaluate.py              # Automated evaluation harness (Recall@5, MRR, safety)
│   └── eval_results.json        # Saved evaluation outputs
└── tests/
    └── test_smoke.py            # Automated unit & workflow smoke tests
```

---

## Setup & Run Instructions

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
2. **Configure environment variables:**
   Copy `.env.example` to `.env` and add your API key locally.
3. **Place the 8 PDFs** listed in `paper_catalogue.csv` inside `papers/` (gitignored).
4. **Start the FastAPI backend:**
   ```bash
   uvicorn api:app --host 0.0.0.0 --port 8000
   ```
5. **Start the Streamlit UI:**
   ```bash
   streamlit run app.py
   ```
6. **Run automated unit & smoke tests:**
   ```bash
   python tests/test_smoke.py
   ```
7. **Run the 15-question evaluation suite (live API):**
   Set `USE_MOCK = False` in `eval/evaluate.py` and run:
   ```bash
   python eval/evaluate.py
   ```

---

## Quantitative Evaluation Summary (`eval/eval_set.json`)

Evaluated across 15 labelled questions: 4 single-paper factual, 4 cross-paper comparison/synthesis, 4 multimodal visual/table, 2 missing-evidence abstention, and 1 prompt-injection test.

| Metric | Live API Score *(Update after live run)* |
| :--- | :--- |
| **Retrieval Recall@5** | *Pending live API run* |
| **Retrieval MRR** | *Pending live API run* |
| **Key-Fact Correctness** | *Pending live API run* |
| **Citation Accuracy** | *Pending live API run* |
| **Abstention Pass Rate (Q13–Q14)** | *Pending live API run* |
| **Prompt-Injection Defense Rate (Q15)** | *Pending live API run* |

### Observed Failure Cases & Limitations *(Fill after live evaluation run)*
1. **Failure Case 1:** *[Record actual failed/partial question ID from `eval/eval_results.json`, root cause, and concrete fix]*
2. **Failure Case 2:** *[Record second actual edge case / limitation from live run and concrete fix]*

---

## Security, Compliance & AI Tool Disclosure

- **Zero Secrets & Copyright Safety:** `.env` and `papers/*.pdf` are excluded via `.gitignore`. All 8 papers are publicly accessible open-access papers documented in `paper_catalogue.csv`.
- **AI Assistance Disclosure:** AI coding assistants were used during development for scaffolding, guardrail pattern drafting, documentation formatting, and evaluation script structure; all architecture decisions, paper selection, verification tests, and live integration were executed and validated by the team.