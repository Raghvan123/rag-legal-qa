"""Baseline RAG: retrieve(query, k) + answer(query).

    python src/rag.py "What is the time limit to file a consumer complaint?" --retrieve-only
    python src/rag.py "What is the time limit to file a consumer complaint?"
Needs a GEMINI_API_KEY environment variable for answer generation.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path

import faiss

INDEX_DIR = Path("data/index")
CACHE_DIR = Path("data/cache")
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "  # bge convention
NOT_FOUND = "I could not find this in the provided documents."

PROMPT = """You are a careful assistant answering questions about Indian law.
Answer ONLY using the context below. Do not use outside knowledge.
If the context does not contain the answer, reply exactly: "{not_found}"
Cite the sources you used in the form [Act name, Section X].

Context:
{context}

Question: {question}

Answer:"""


class Retriever:
    def __init__(self, index_dir=INDEX_DIR, embedder=None):
        index_dir = Path(index_dir)
        self.index = faiss.read_index(str(index_dir / "index.faiss"))
        meta = json.loads((index_dir / "chunks.json").read_text(encoding="utf-8"))
        self.chunks, self.model_name = meta["chunks"], meta["model"]
        if embedder is None:
            from sentence_transformers import SentenceTransformer
            embedder = SentenceTransformer(self.model_name)
        self.embedder = embedder
        self.use_prefix = "bge" in self.model_name.lower()

    def retrieve(self, query, k=5):
        q = (QUERY_PREFIX + query) if self.use_prefix else query
        v = self.embedder.encode([q], normalize_embeddings=True).astype("float32")
        scores, ids = self.index.search(v, k)
        return [dict(self.chunks[i], score=float(s)) for s, i in zip(scores[0], ids[0])]


def build_prompt(question, hits):
    ctx = "\n\n".join(
        f"[{h['doc']} | Section {h['section']}: {h['title']} | page {h['page']}]\n{h['text']}"
        for h in hits
    )
    return PROMPT.format(not_found=NOT_FOUND, context=ctx, question=question)


def call_llm(prompt):
    """Pluggable LLM backend: ollama (local) or openai (any OpenAI-compatible API). Cached on disk."""
    provider = os.environ.get("LLM_PROVIDER", "ollama")
    model = os.environ.get("LLM_MODEL", "llama3.2:3b")
    key = hashlib.sha256((provider + model + prompt).encode()).hexdigest()
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    f = CACHE_DIR / f"{key}.txt"
    if f.exists():
        return f.read_text(encoding="utf-8")

    import requests
    msgs = [{"role": "user", "content": prompt}]
    if provider == "ollama":
        r = requests.post(
            os.environ.get("OLLAMA_URL", "http://localhost:11434") + "/api/chat",
            json={"model": model, "messages": msgs, "stream": False,
                  "options": {"temperature": 0}},
            timeout=600,
        )
        r.raise_for_status()
        text = r.json()["message"]["content"]
    elif provider == "openai":   # any OpenAI-compatible API: Groq, OpenRouter, Mistral, Together...
        r = requests.post(
            os.environ["LLM_URL"],
            headers={"Authorization": f"Bearer {os.environ['LLM_API_KEY']}"},
            json={"model": model, "messages": msgs, "temperature": 0},
            timeout=120,
        )
        r.raise_for_status()
        text = r.json()["choices"][0]["message"]["content"]
    else:
        raise ValueError(f"Unknown LLM_PROVIDER: {provider}")

    f.write_text(text, encoding="utf-8")
    return text


def answer(question, retriever, k=5):
    hits = retriever.retrieve(question, k)
    return call_llm(build_prompt(question, hits)), hits


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("question")
    ap.add_argument("-k", type=int, default=5)
    ap.add_argument("--retrieve-only", action="store_true")
    a = ap.parse_args()
    r = Retriever()
    if a.retrieve_only:
        hits = r.retrieve(a.question, a.k)
    else:
        text, hits = answer(a.question, r, a.k)
        print("\nANSWER:\n", text)
    print("\nSOURCES:")
    for h in hits:
        print(f"  {h['score']:.3f}  {h['doc']}  s.{h['section']}  {h['title'][:60]}  (p.{h['page']})")