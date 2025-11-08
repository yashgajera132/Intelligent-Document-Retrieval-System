import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # OpenRouter Configuration
    OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "your-openrouter-api-key-here")
    OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
    
    # Embedding Model Configuration
    EMBEDDING_MODEL = "all-MiniLM-L6-v2"
    EMBEDDING_DIMENSION = 384
    
    # Chunking Configuration
    CHUNK_SIZE = 500
    CHUNK_OVERLAP = 50
    
    # Vector Database Configuration
    VECTOR_DB_PATH = "vector_db"
    
    # Retrieval Configuration
    TOP_K_CHUNKS = 5
    SIMILARITY_THRESHOLD = 0.3  
    
    # LLM Configuration
    LLM_MODEL = "openai/gpt-oss-20b:free" 
    MAX_TOKENS = 500
    TEMPERATURE = 0.7