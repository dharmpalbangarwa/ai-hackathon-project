import csv
import os
import pymupdf  # PyMuPDF library for reading PDFs

PAPERS_DIR = "papers"
CATALOGUE_FILE = "paper_catalogue.csv"

# 1. Protect your public GitHub repo from secrets and copyrighted PDFs
gitignore_rules = ["papers/*.pdf", ".env", "venv/", "chroma_db/", "__pycache__/"]
existing_rules = open(".gitignore").read() if os.path.exists(".gitignore") else ""
with open(".gitignore", "a", encoding="utf-8") as g:
    for rule in gitignore_rules:
        if rule not in existing_rules:
            g.write(f"\n{rule}")

# 2. Scan every PDF inside your papers/ folder
pdf_files = sorted([f for f in os.listdir(PAPERS_DIR) if f.lower().endswith(".pdf")])

rows = []
for index, filename in enumerate(pdf_files, start=1):
    full_path = os.path.join(PAPERS_DIR, filename)
    doc = pymupdf.open(full_path)
    meta = doc.metadata or {}  # Reads embedded PDF title/author if available
    page_count = len(doc)
    doc.close()

    rows.append({
        "paper_id": f"P{index:02d}",                       # Creates P01, P02, ... P08
        "title": meta.get("title") or filename,            # Fill cleanly if blank
        "authors": meta.get("author") or "TODO_FILL",
        "year": "TODO_FILL",
        "source_site": "TODO_FILL (e.g., arXiv / ACL)",
        "url": "TODO_FILL",
        "license": "TODO_FILL (e.g., CC-BY-4.0)",
        "filename": f"papers/{filename}",
        "pages": page_count,
        "has_visuals": "Yes/No (list Fig/Table)",
        "paper_type": "Original Experimental / Survey"
    })

# 3. Save the catalogue CSV
with open(CATALOGUE_FILE, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=rows[0].keys())
    writer.writeheader()
    writer.writerows(rows)

print(f"Created {CATALOGUE_FILE} with {len(rows)} papers and updated .gitignore!")