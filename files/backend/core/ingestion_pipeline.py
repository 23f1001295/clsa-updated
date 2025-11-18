import asyncio
from core.pdf_adapter import PDFAdapter
from core.chunker import Chunker
from core.embedding_adapter import EmbeddingAdapter
from core.vector_adapter import VectorAdapter
from core.rag_pipeline import ProvenanceChunk
import os

class IngestionPipeline:
    def __init__(
        self,
        pdf_adapter: PDFAdapter,
        chunker: Chunker,
        embedder: EmbeddingAdapter,
        vector_adapter: VectorAdapter
    ):
        self.pdf_adapter = pdf_adapter
        self.chunker = chunker
        self.embedder = embedder
        self.vector_adapter = vector_adapter

    async def ingest_pdf(self, file_path: str, doc_meta: dict, ticker: str | None = None) -> dict:
        # 0. Save orig file to object storage (done before calling pipeline!)
        # 1. Extract text, tables, and images
        extract_result = self.pdf_adapter.extract(file_path)
        pages = extract_result["pages"] # [{page, text, tables}]
        # 2. Chunk with metadata
        doc_chunks = self.chunker.chunk(pages)
        chunks_text = [chunk["chunk_text"] for chunk in doc_chunks]
        # 3. Embed
        embeddings = self.embedder.embed(chunks_text)
        # 4. Store in Vector DB (with provenance)
        meta = []
        for i, chunk in enumerate(doc_chunks):
            meta.append({
                "ticker": ticker,
                "filename": extract_result["filename"],
                "page_start": chunk["page_start"],
                "page_end": chunk["page_end"],
                # Attach original section headings, table_ids, etc. if present
            })
        vec_ids = self.vector_adapter.add_vectors(embeddings, meta)
        return {
            "chunks_count": len(doc_chunks),
            "vec_ids": vec_ids
        }