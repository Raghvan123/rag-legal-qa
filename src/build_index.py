"""Embed all chunks and save a FAISS index.

Usage:
    python src/build_index.py
    python src/build_index.py --size 300 --overlap 40 --model BAAI/bge-small-en-v1.5
"""
import argparse
import json
from pathlib import Path

import faiss
import numpy as np

from chunk import chunk_all

INDEX_DIR = Path("data/index")


def get_embedder(model_name):
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(model_name)


def build(size=300, overlap=40, model_name="BAAI/bge-small-en-v1.5",
          out_dir=INDEX_DIR, embedder=None):
    chunks = chunk_all(size, overlap)
    embedder = embedder or get_embedder(model_name)
    print(f"{len(chunks)} chunks -> embedding with {model_name} ...")
    vecs = embedder.encode(
        [c["embed_text"] for c in chunks],
        batch_size=32, show_progress_bar=True, normalize_embeddings=True,
    ).astype("float32")

    index = faiss.IndexFlatIP(vecs.shape[1])   # inner product == cosine (vectors normalised)
    index.add(vecs)

    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    faiss.write_index(index, str(out_dir / "index.faiss"))
    meta = {"size": size, "overlap": overlap, "model": model_name, "chunks": chunks}
    (out_dir / "chunks.json").write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
    print(f"Saved index ({index.ntotal} vectors, dim {vecs.shape[1]}) to {out_dir}/")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", type=int, default=300, help="chunk size in words")
    ap.add_argument("--overlap", type=int, default=40)
    ap.add_argument("--model", default="BAAI/bge-small-en-v1.5")
    ap.add_argument("--out", default=str(INDEX_DIR))
    a = ap.parse_args()
    build(a.size, a.overlap, a.model, a.out)