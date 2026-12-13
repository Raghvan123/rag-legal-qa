"""How many chunks are longer than the embedding model can read?

    python src/token_check.py
Text beyond the model's max_seq_length is silently cut off before embedding.
"""
from chunk import chunk_all

MODELS = ["BAAI/bge-small-en-v1.5", "sentence-transformers/all-MiniLM-L6-v2"]
SIZES = [(150, 20), (300, 40), (600, 80)]


def report(model, name, sizes=SIZES):
    limit = model.max_seq_length
    print(f"\n{name}: max_seq_length = {limit} tokens")
    for size, overlap in sizes:
        lens = [len(model.tokenizer(c["embed_text"])["input_ids"]) for c in chunk_all(size, overlap)]
        cut = sum(1 for n in lens if n > limit)
        mean_lost = sum(max(0, n - limit) for n in lens) / max(1, cut)
        print(f"  {size:4d} words: {len(lens):4d} chunks, longest {max(lens):4d} tokens, "
              f"{cut:4d} truncated ({100 * cut / len(lens):.0f}%), avg tokens cut when truncated: {mean_lost:.0f}")


if __name__ == "__main__":
    from sentence_transformers import SentenceTransformer
    for name in MODELS:
        report(SentenceTransformer(name), name)