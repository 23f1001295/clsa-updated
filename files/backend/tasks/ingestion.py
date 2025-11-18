import asyncio
from core.ingestion_pipeline import IngestionPipeline
from core.pdf_adapter import PDFAdapter
from core.chunker import Chunker
from core.embedding_adapter import EmbeddingAdapter
from core.vector_adapter import VectorAdapter

async def process_ingestion(file_path, doc_meta, ticker):
    # Compose pipeline with adapters
    pipeline = IngestionPipeline(
        pdf_adapter=PDFAdapter(),
        chunker=Chunker(chunk_size=2000, overlap=0.2),
        embedder=EmbeddingAdapter(),
        vector_adapter=VectorAdapter()
    )
    result = await pipeline.ingest_pdf(file_path, doc_meta, ticker)
    # Optionally update DB with ingestion log
    print(f"Ingestion for {file_path} complete: {result}")
    return result