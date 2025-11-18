from core.embedding_adapter import EmbeddingAdapter

def test_sentence_transformers_embedder():
    embedder = EmbeddingAdapter(provider="sentence-transformers")
    embs = embedder.embed(["The quick brown fox", "jumps over the lazy dog"])
    assert len(embs) == 2
    assert len(embs[0]) == len(embs[1])
    assert isinstance(embs[0][0], float) or isinstance(embs[0][0], int)