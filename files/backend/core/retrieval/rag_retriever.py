"""
RAG Retriever with vector search + BM25 fallback
"""
from typing import List, Dict, Optional
from core.vector_adapter import VectorAdapter
from core.embedding_adapter import EmbeddingAdapter
import math


class RAGRetriever:
    """Retrieve relevant chunks using vector search with BM25 fallback"""
    
    def __init__(self, vector_adapter: VectorAdapter, embedder: EmbeddingAdapter):
        self.vector_adapter = vector_adapter
        self.embedder = embedder
        self.bm25_index = None  # Lazy initialization
    
    def retrieve(self, query: str, top_k: int = 10, 
                 ticker: Optional[str] = None,
                 use_bm25_fallback: bool = True) -> List[Dict]:
        """
        Retrieve top-k relevant chunks for query.
        
        Returns:
            List of chunk dicts with:
            - text: chunk text
            - source_id: source identifier
            - page: page number
            - score: relevance score
            - metadata: additional metadata
        """
        # Primary: Vector search
        query_embedding = self.embedder.embed([query])[0]
        vector_results = self.vector_adapter.query(
            query_embedding, 
            top_k=top_k * 2,  # Get more for reranking
            filter={"ticker": ticker} if ticker else None
        )
        
        # Convert to standard format
        results = []
        for res in vector_results:
            meta = res.get("meta", {})
            results.append({
                "text": meta.get("chunk_text", ""),
                "source_id": meta.get("source_id", meta.get("filename", "Unknown")),
                "page": meta.get("page_start", 0),
                "score": res.get("score", 0.0),
                "metadata": meta,
                "retrieval_method": "vector"
            })
        
        # Rerank and limit
        results = sorted(results, key=lambda x: x["score"], reverse=True)[:top_k]
        
        # If vector search returns few results, use BM25 fallback
        if use_bm25_fallback and len(results) < top_k:
            bm25_results = self._bm25_retrieve(query, top_k - len(results), ticker)
            # Merge and deduplicate
            seen_texts = {r["text"][:50] for r in results}
            for bm25_res in bm25_results:
                if bm25_res["text"][:50] not in seen_texts:
                    results.append(bm25_res)
                    seen_texts.add(bm25_res["text"][:50])
        
        return results[:top_k]
    
    def _bm25_retrieve(self, query: str, top_k: int, ticker: Optional[str] = None) -> List[Dict]:
        """
        BM25 retrieval fallback.
        In production, use a proper BM25 library like rank-bm25.
        This is a simplified implementation.
        """
        try:
            from rank_bm25 import BM25Okapi
        except ImportError:
            # Fallback if rank-bm25 not installed
            return self._simple_keyword_retrieve(query, top_k, ticker)
        
        # Get all chunks for ticker (or all if no ticker)
        # This is simplified - in production, maintain BM25 index
        all_chunks = self._get_all_chunks(ticker)
        if not all_chunks:
            return []
        
        # Tokenize
        tokenized_corpus = [chunk["text"].lower().split() for chunk in all_chunks]
        bm25 = BM25Okapi(tokenized_corpus)
        
        # Query
        tokenized_query = query.lower().split()
        scores = bm25.get_scores(tokenized_query)
        
        # Get top-k
        top_indices = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:top_k]
        
        results = []
        for idx in top_indices:
            chunk = all_chunks[idx]
            results.append({
                "text": chunk["text"],
                "source_id": chunk.get("source_id", "Unknown"),
                "page": chunk.get("page", 0),
                "score": float(scores[idx]),
                "metadata": chunk.get("metadata", {}),
                "retrieval_method": "bm25"
            })
        
        return results
    
    def _get_all_chunks(self, ticker: Optional[str] = None) -> List[Dict]:
        """Get all chunks (simplified - in production, query from DB)"""
        # This would query from Postgres in production
        # For now, return empty list
        return []
    
    def _simple_keyword_retrieve(self, query: str, top_k: int, ticker: Optional[str] = None) -> List[Dict]:
        """Simple keyword-based retrieval as ultimate fallback"""
        # This is a placeholder - in production, maintain proper index
        return []
    
    def retrieve_with_provenance(self, query: str, top_k: int = 10,
                                ticker: Optional[str] = None) -> Dict:
        """
        Retrieve with detailed provenance information.
        
        Returns:
            {
                "chunks": List[Dict],
                "provenance_summary": Dict,
                "total_sources": int
            }
        """
        chunks = self.retrieve(query, top_k, ticker)
        
        # Build provenance summary
        sources = {}
        for chunk in chunks:
            source_id = chunk["source_id"]
            if source_id not in sources:
                sources[source_id] = {
                    "source_id": source_id,
                    "pages": set(),
                    "chunk_count": 0,
                    "avg_score": 0.0
                }
            sources[source_id]["pages"].add(chunk["page"])
            sources[source_id]["chunk_count"] += 1
            sources[source_id]["avg_score"] += chunk["score"]
        
        # Calculate averages
        for source in sources.values():
            source["avg_score"] /= source["chunk_count"]
            source["pages"] = sorted(list(source["pages"]))
        
        return {
            "chunks": chunks,
            "provenance_summary": {
                "sources": list(sources.values()),
                "total_sources": len(sources),
                "total_chunks": len(chunks)
            }
        }

