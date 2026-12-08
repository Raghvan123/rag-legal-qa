import pymupdf as fitz
import re
import json
from pathlib import Path
from collections import Counter

RAW_DIR = Path("data/raw")
OUT_DIR = Path("data/processed")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def extract_pages(pdf_path):
    doc = fitz.open(pdf_path)
    return [{"page": i, "text": page.get_text("text")}
            for i, page in enumerate(doc, start=1)]


def find_repeated_lines(pages, threshold=0.5):
    counts = Counter()
    for p in pages:
        counts.update({l.strip() for l in p["text"].splitlines() if l.strip()})
    n = len(pages)
    return {l for l, c in counts.items() if c / n > threshold and len(l) < 120}


def clean_text(text, repeated):
    lines = []
    for line in text.splitlines():
        s = line.strip()
        if not s or s in repeated or s == "IndiaCode":
            continue
        if re.fullmatch(r"\d+", s):
            continue
        lines.append(s)
    text = "\n".join(lines)
    text = re.sub(r"-\n(\w)", r"-\1", text)
    text = re.sub(r"(?<![.:;—])\n(?!\d+\.|\(\w+\))", " ", text)
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


def process(pdf_path):
    pages = extract_pages(pdf_path)
    repeated = find_repeated_lines(pages)
    out = []
    for p in pages:
        cleaned = clean_text(p["text"], repeated)
        if cleaned:
            out.append({"doc": pdf_path.stem, "page": p["page"], "text": cleaned})
    return out


if __name__ == "__main__":
    for pdf in sorted(RAW_DIR.glob("*.pdf")):
        records = process(pdf)
        with open(OUT_DIR / f"{pdf.stem}.jsonl", "w", encoding="utf-8") as f:
            for r in records:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        total = sum(len(r["text"]) for r in records)
        print(f"{pdf.name}: {len(records)} pages, {total:,} chars "
              f"(avg {total // max(len(records), 1)}/page)")