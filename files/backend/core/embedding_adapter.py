import os
from typing import List, Union
import asyncio

class EmbeddingAdapter:
    """Enhanced embedding adapter with multiple provider support"""
    
    def __init__(self, provider=None):
        provider = provider or os.environ.get("EMBEDDINGS_PROVIDER", "sentence-transformers")
        self.provider = provider
        self.model = None
        self._initialize_provider()
    
    def _initialize_provider(self):
        """Initialize embedding provider"""
        if self.provider == "sentence-transformers":
            from sentence_transformers import SentenceTransformer
            # Use better model for production
            model_name = os.environ.get("SENTENCE_TRANSFORMER_MODEL", "all-mpnet-base-v2")
            self.model = SentenceTransformer(model_name)
        elif self.provider == "openai":
            import openai
            self.openai_client = openai.AsyncOpenAI(api_key=os.getenv("OPENAI_API_KEY"))
            self.model_name = os.environ.get("OPENAI_EMBEDDING_MODEL", "text-embedding-3-large")
        elif self.provider == "gemini":
            import google.generativeai as genai
            genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))
            self.model = None  # Gemini embeddings via API
        else:
            self.model = None

    def embed(self, texts: Union[str, List[str]]) -> List[List[float]]:
        """Generate embeddings synchronously"""
        if isinstance(texts, str):
            texts = [texts]
        
        if self.provider == "sentence-transformers":
            if self.model:
                return self.model.encode(texts, show_progress_bar=False).tolist()
        elif self.provider == "openai":
            import asyncio
            return asyncio.run(self._embed_openai_async(texts))
        elif self.provider == "gemini":
            # Gemini embeddings via API
            return self._embed_gemini(texts)
        
        # Fallback dummy embeddings
        return [[0.] * 384 for _ in texts]
    
    async def embed_async(self, texts: Union[str, List[str]]) -> List[List[float]]:
        """Generate embeddings asynchronously"""
        if isinstance(texts, str):
            texts = [texts]
        
        if self.provider == "openai":
            return await self._embed_openai_async(texts)
        elif self.provider == "sentence-transformers":
            # Run in thread pool for async
            import asyncio
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(None, self.embed, texts)
        elif self.provider == "gemini":
            return self._embed_gemini(texts)
        
        return [[0.] * 384 for _ in texts]
    
    async def _embed_openai_async(self, texts: List[str]) -> List[List[float]]:
        """OpenAI async embedding"""
        try:
            response = await self.openai_client.embeddings.create(
                model=self.model_name,
                input=texts
            )
            return [item.embedding for item in response.data]
        except Exception as e:
            print(f"OpenAI embedding error: {e}")
            return [[0.] * 3072 for _ in texts]  # text-embedding-3-large dimension
    
    def _embed_gemini(self, texts: List[str]) -> List[List[float]]:
        """Gemini embeddings (placeholder - Gemini doesn't have direct embedding API)"""
        # In production, use sentence-transformers as fallback
        if not self.model:
            from sentence_transformers import SentenceTransformer
            self.model = SentenceTransformer("all-mpnet-base-v2")
        return self.model.encode(texts, show_progress_bar=False).tolist()