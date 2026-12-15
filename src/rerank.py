"""Two-stage retrieval: the embedding index finds many candidates, then a cross-encoder
reads (question, passage) together and re-orders them.

Use it as a drop-in replacement for Retriever:
    from rag import Retriever
    from rerank import RerankRetriever
    r = RerankRetriever(Retriever("data/index"), candidates=20)
    hits = r.retrieve("question", k=5)

Scores returned are cross-encoder scores (not cosine similarities); the original
embedding score is kept as hit["dense_score"].
"""

DEFAULT_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"


def load_cross_encoder(name):
    from sentence_transformers import CrossEncoder
    return CrossEncoder(name, max_length=512)


class RerankRetriever:
    def __init__(self, base, model=DEFAULT_MODEL, candidates=20):
        self.base = base
        self.candidates = candidates
        self.ce = load_cross_encoder(model) if isinstance(model, str) else model
        label = model if isinstance(model, str) else "custom"
        self.model_name = f"{base.model_name}+rerank[{label}]"

    def retrieve(self, query, k=5):
        pool = self.base.retrieve(query, max(self.candidates, k))
        scores = self.ce.predict([(query, h["embed_text"]) for h in pool])
        ranked = sorted(zip(scores, pool), key=lambda x: -float(x[0]))[:k]
        return [dict(h, dense_score=h["score"], score=float(s)) for s, h in ranked]