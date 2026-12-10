
import json
from pathlib import Path

from src.retriever import add_chunks, collection

# Path to Member 1's ingestion output
json_path = Path("member1_ingestion/output/ingested_corpus.json")

# Load the extracted corpus
with open(json_path, "r", encoding="utf-8") as file:
    corpus = json.load(file)

ingested_chunks = corpus["chunks"]

print(f"Total chunks received: {len(ingested_chunks)}")

# Convert ingestion format into retriever format
formatted_chunks = []

for chunk in ingested_chunks:
    metadata = {
        "paper_id": chunk["paper_id"],
        "title": chunk["source_file"],
        "source_file": chunk["source_file"],
        "page": chunk["page_num"],
        "content_type": chunk["content_type"],
    }

    # Add optional metadata only when it is not None
    optional_fields = ["ref_label", "caption", "image_path"]

    for field in optional_fields:
        if chunk.get(field) is not None:
            metadata[field] = str(chunk[field])

    formatted_chunks.append({
        "id": chunk["chunk_id"],
        "text": chunk["text"],
        "metadata": metadata,
    })

# Embed and store in batches
batch_size = 64

for start in range(0, len(formatted_chunks), batch_size):
    batch = formatted_chunks[start:start + batch_size]

    add_chunks(batch)

    print(
        f"Embedded and stored "
        f"{min(start + batch_size, len(formatted_chunks))}"
        f"/{len(formatted_chunks)} chunks"
    )

print("\nEmbedding completed successfully!")
print("Total chunks in ChromaDB:", collection.count())
