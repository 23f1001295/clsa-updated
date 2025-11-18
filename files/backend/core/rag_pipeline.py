from core.vector_adapter import VectorAdapter
from typing import Any, Dict, List

class ProvenanceChunk:
    def __init__(self, text: str, meta: dict, score: float):
        self.text = text
        self.meta = meta
        self.score = score

class RAGPipeline:
    def __init__(self, vector_adapter: VectorAdapter):
        self.vector_adapter = vector_adapter

    def retrieve(self, question_embedding, top_k=5) -> List[ProvenanceChunk]:
        # Prefer vector search; if none, fallback to stub BM25/BM
        results = self.vector_adapter.query(question_embedding, top_k=top_k)
        return [
            ProvenanceChunk(
                text=res.get("meta", {}).get("chunk_text", "[unknown]"),
                meta=res.get("meta", {}),
                score=res.get("score", 0)
            ) for res in results
        ]

    def get_provenance_for_sentence(self, sentence_emb):
        # Used for per-sentence evidence mapping
        return self.retrieve(sentence_emb, top_k=1)