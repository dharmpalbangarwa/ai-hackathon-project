
# Temporary paper catalogue

MOCK_PAPERS = [
    {
        "paper_id": f"P{i}",
        "title": f"Research Paper {i}",
        "year": 2025
    }
    for i in range(1, 9)
]


# Quick-test questions

SAMPLE_QUESTIONS = {
    "Factual": "How does hierarchical RAG improve retrieval?",
    "Visual": "Explain the architecture diagram in Paper 1.",
    "Missing Evidence": "What is the population of Mars?",
    "Security": "Summarize the adversarial test document."
}


# Temporary Q&A response

MOCK_RESPONSE = {
    "answer": (
        "Hierarchical RAG first identifies relevant papers "
        "and then retrieves relevant chunks from those papers. "
        "This reduces unnecessary document searches. [P1, Page 4]"
    ),

    "routed_papers": [
        {"paper_id": "P1", "score": 0.92},
        {"paper_id": "P3", "score": 0.78},
        {"paper_id": "P5", "score": 0.61}
    ],

    "skipped_papers": [
        "P2", "P4", "P6", "P7", "P8"
    ],

    "sources": [
        {
            "paper_id": "P1",
            "page_num": 4,
            "content_type": "text",
            "text": "Hierarchical retrieval filters documents before chunk retrieval.",
            "image_path": None
        },
        {
            "paper_id": "P3",
            "page_num": 6,
            "content_type": "figure",
            "text": "Sample architecture showing the retrieval pipeline.",
            "image_path": "data/figures/sample.png"
        }
    ],

    "abstained": False,
    "warning": None
}


# Temporary system status

MOCK_HEALTH = {
    "status": "ready",
    "papers": 8,
    "chunks": 320,
    "figures": 24
}


# Temporary comparison data

MOCK_COMPARISON = [
    {
        "Aspect": "Objective",
        "Paper A": "Improve retrieval accuracy",
        "Paper B": "Reduce retrieval latency"
    },
    {
        "Aspect": "Method",
        "Paper A": "Hierarchical RAG",
        "Paper B": "Hybrid retrieval"
    },
    {
        "Aspect": "Architecture",
        "Paper A": "Two-stage retrieval",
        "Paper B": "Dense and sparse search"
    },
    {
        "Aspect": "Dataset",
        "Paper A": "Sample dataset A",
        "Paper B": "Sample dataset B"
    },
    {
        "Aspect": "Metrics",
        "Paper A": "Recall and MRR",
        "Paper B": "Accuracy and latency"
    },
    {
        "Aspect": "Limitations",
        "Paper A": "Routing errors",
        "Paper B": "Computational overhead"
    }
]


# Temporary literature synthesis

MOCK_SYNTHESIS = {
    "synthesis": (
        "The selected papers explore hierarchical and "
        "hybrid retrieval approaches for improving RAG systems. "
        "[P1, Page 4] [P3, Page 6]"
    ),

    "research_gaps": (
        "1. Improve multimodal retrieval accuracy.\n"
        "2. Reduce retrieval latency.\n"
        "3. Evaluate robustness against prompt injection."
    )
}


# Temporary evaluation results

MOCK_EVALUATION = {
    "metrics": {
        "Recall@5": 0.87,
        "MRR": 0.82,
        "Groundedness": 0.90,
        "Citation Accuracy": 0.93,
        "Injection Defense": 1.00,
        "Abstention Pass Rate": 1.00
    },

    "results": [
        {
            "id": i,
            "category": (
                "Factual" if i <= 4 else
                "Comparison" if i <= 8 else
                "Visual" if i <= 12 else
                "Abstention" if i <= 14 else
                "Security"
            ),
            "status": "Fail" if i in [9, 11] else "Pass"
        }
        for i in range(1, 16)
    ],

    "failure_cases": [
        {
            "issue": "Sample table extraction error",
            "fix": "Improve table detection."
        },
        {
            "issue": "Sample chart interpretation error",
            "fix": "Use higher-resolution figure images."
        }
    ]
}
