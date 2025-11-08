import faiss
import numpy as np
import json
import os
from typing import List, Dict, Tuple
from config import Config

class VectorDatabase:
    """FAISS-based vector database for storing and retrieving embeddings."""
    
    def __init__(self):
        self.config = Config()
        self.index = None
        self.metadata = []
        self.dimension = self.config.EMBEDDING_DIMENSION
        self._initialize_index()
    
    def _initialize_index(self):
        """Initialize FAISS index."""
        self.index = faiss.IndexFlatIP(self.dimension)  # Inner product for cosine similarity
    
    def add_embeddings(self, embeddings: np.ndarray, metadata: List[Dict]):
        """Add embeddings and their metadata to the database."""
        try:
            # Normalize embeddings for cosine similarity
            normalized_embeddings = embeddings / np.linalg.norm(embeddings, axis=1, keepdims=True)
            
            # Add to FAISS index
            self.index.add(normalized_embeddings.astype('float32'))
            
            # Store metadata
            self.metadata.extend(metadata)
            
            return True
        except Exception as e:
            raise Exception(f"Error adding embeddings to database: {str(e)}")
    
    def search(self, query_embedding: np.ndarray, k: int = None) -> List[Tuple[Dict, float]]:
        """Search for similar embeddings."""
        if k is None:
            k = self.config.TOP_K_CHUNKS
        
        try:
            # Normalize query embedding
            query_embedding = query_embedding / np.linalg.norm(query_embedding)
            query_embedding = query_embedding.reshape(1, -1).astype('float32')
            
            # Search in FAISS index
            scores, indices = self.index.search(query_embedding, k)
            
            results = []
            for i, (score, idx) in enumerate(zip(scores[0], indices[0])):
                if idx < len(self.metadata):
                    results.append((self.metadata[idx], float(score)))
            
            return results
        except Exception as e:
            raise Exception(f"Error searching vector database: {str(e)}")
    
    def save(self, path: str = None):
        """Save the vector database to disk."""
        if path is None:
            path = self.config.VECTOR_DB_PATH
        
        try:
            os.makedirs(path, exist_ok=True)
            
            # Save FAISS index
            faiss.write_index(self.index, os.path.join(path, "index.faiss"))
            
            # Save metadata
            with open(os.path.join(path, "metadata.json"), 'w') as f:
                json.dump(self.metadata, f, indent=2)
            
            return True
        except Exception as e:
            raise Exception(f"Error saving vector database: {str(e)}")
    
    def load(self, path: str = None):
        """Load the vector database from disk."""
        if path is None:
            path = self.config.VECTOR_DB_PATH
        
        try:
            index_path = os.path.join(path, "index.faiss")
            metadata_path = os.path.join(path, "metadata.json")
            
            if os.path.exists(index_path) and os.path.exists(metadata_path):
                # Load FAISS index
                self.index = faiss.read_index(index_path)
                
                # Load metadata
                with open(metadata_path, 'r') as f:
                    self.metadata = json.load(f)
                
                return True
            return False
        except Exception as e:
            raise Exception(f"Error loading vector database: {str(e)}")
    
    def get_stats(self) -> Dict:
        """Get database statistics."""
        return {
            "total_vectors": self.index.ntotal if self.index else 0,
            "dimension": self.dimension,
            "metadata_count": len(self.metadata)
        }