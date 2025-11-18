import os
from chromadb import PersistentClient
from chromadb.utils import embedding_functions

# Pinecone stub omitted for brevity; real impl will switch by VECTOR_DB_PROVIDER

class VectorAdapter:
    def __init__(self):
        provider = os.getenv("VECTOR_DB_PROVIDER", "chroma")
        self.provider = provider
        if provider == "chroma":
            path = os.getenv("CHROMA_PATH", "./vectors")
            self.client = PersistentClient(path)
            if not self.client.list_collections():
                self.collection = self.client.create_collection(
                    "research_chunks"
                )
            else:
                self.collection = self.client.get_collection(
                    "research_chunks"
                )
            self.embed_fn = embedding_functions.DefaultEmbeddingFunction()
        elif provider == "pinecone":
            # TODO: implement Pinecone adapter (stub)
            self.collection = None

    def add_vectors(self, vectors, metas):
        if self.provider == "chroma":
            ids = [f"chunk-{i}" for i in range(len(vectors))]
            self.collection.add(
                embeddings=vectors,
                metadatas=metas,
                ids=ids
            )
            return ids
        return []

    def query(self, query_vector, top_k=5, filter=None):
        if self.provider == "chroma":
            q = self.collection.query(
                query_embeddings=[query_vector], n_results=top_k
            )
            results = []
            for md, dist in zip(q["metadatas"][0], q["distances"][0]):
                results.append({"meta": md, "score": 1.0 - dist})
            return results
        # else: stub
        return []