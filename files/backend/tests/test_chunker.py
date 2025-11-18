from core.chunker import Chunker

def test_chunker_basic():
    chunker = Chunker(chunk_size=100, overlap=0.2)
    pages = [
        {"page": 1, "text": "a" * 120},
        {"page": 2, "text": "b" * 90},
    ]
    chunks = chunker.chunk(pages)
    assert len(chunks) == 2
    assert chunks[0]["chunk_text"].startswith("a")
    assert chunks[1]["chunk_text"].startswith("b")

def test_overlap_chunks():
    chunker = Chunker(chunk_size=10, overlap=0.5)
    pages = [{"page": 1, "text": "abcdefghij"*3}]
    chunks = chunker.chunk(pages)
    # With 30 chars, should get at least 2 chunks if overlap applies
    assert len(chunks) >= 2