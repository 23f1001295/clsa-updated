import os

class Settings:
    DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/clsa")
    REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    S3_ENDPOINT = os.getenv("S3_ENDPOINT", "http://localhost:9000")
    S3_BUCKET = os.getenv("S3_BUCKET", "clsa-pdfs")
    ALLOWED_ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:3000")
    
    # LLM Provider Configuration
    LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai")  # openai, anthropic, gemini
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
    
    # Embedding Configuration
    EMBEDDINGS_PROVIDER = os.getenv("EMBEDDINGS_PROVIDER", "sentence-transformers")
    
    # Vector DB Configuration
    VECTOR_DB_PROVIDER = os.getenv("VECTOR_DB_PROVIDER", "chroma")
    CHROMA_PATH = os.getenv("CHROMA_PATH", "./vectors")
    PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
    PINECONE_ENVIRONMENT = os.getenv("PINECONE_ENVIRONMENT")

settings = Settings()