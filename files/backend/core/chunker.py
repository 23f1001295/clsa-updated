class Chunker:
    def __init__(self, chunk_size=4000, overlap=0.2):
        self.chunk_size = chunk_size
        self.overlap = overlap

    def chunk(self, pages):
        # Simple stub: breaks text into chunks with overlap, tracks provenance
        # TODO: real token estimation and overlap logic
        chunks = []
        for page in pages:
            chunks.append({
                "chunk_text": page["text"][:self.chunk_size],
                "page_start": page["page"],
                "page_end": page["page"]
            })
        return chunks