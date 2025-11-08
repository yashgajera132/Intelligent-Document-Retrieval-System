import os
from typing import List, Dict, Tuple
from document_processor import DocumentProcessor
from embedding_service import EmbeddingService
from vector_database import VectorDatabase
from llm_service import LLMService
from config import Config

class KnowledgeBase:
    """Main knowledge base system that orchestrates document ingestion and retrieval."""
    
    def __init__(self):
        self.config = Config()
        self.document_processor = DocumentProcessor()
        self.embedding_service = EmbeddingService()
        self.vector_db = VectorDatabase()
        self.llm_service = LLMService()
        
        # Try to load existing database
        self.vector_db.load()
    
    def ingest_document(self, pdf_path: str, document_name: str = None) -> Dict:
        """Ingest a PDF document into the knowledge base."""
        try:
            if not os.path.exists(pdf_path):
                raise FileNotFoundError(f"PDF file not found: {pdf_path}")
            
            if document_name is None:
                document_name = os.path.basename(pdf_path)
            
            # Extract text from PDF
            text = self.document_processor.extract_text_from_pdf(pdf_path)
            
            # Chunk the text
            chunks = self.document_processor.chunk_text(text)
            
            # Generate embeddings for chunks
            chunk_texts = [chunk['text'] for chunk in chunks]
            embeddings = self.embedding_service.generate_embeddings(chunk_texts)
            
            # Prepare metadata
            metadata = []
            for i, chunk in enumerate(chunks):
                metadata.append({
                    'chunk_id': chunk['id'],
                    'document_name': document_name,
                    'text': chunk['text'],
                    'length': chunk['length'],
                    'start_pos': chunk['start_pos']
                })
            
            # Add to vector database
            self.vector_db.add_embeddings(embeddings, metadata)
            
            # Save database
            self.vector_db.save()
            
            return {
                "status": "success",
                "document_name": document_name,
                "chunks_processed": len(chunks),
                "total_characters": len(text)
            }
            
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }
    
    def query(self, question: str) -> Dict:
        """Query the knowledge base and return an answer."""
        try:
            # Generate embedding for the question
            query_embedding = self.embedding_service.generate_single_embedding(question)
            
            # Search for relevant chunks
            search_results = self.vector_db.search(query_embedding, self.config.TOP_K_CHUNKS)
            
            # Filter results by similarity threshold
            relevant_chunks = []
            for chunk_metadata, score in search_results:
                if score >= self.config.SIMILARITY_THRESHOLD:
                    relevant_chunks.append({
                        'text': chunk_metadata['text'],
                        'document_name': chunk_metadata['document_name'],
                        'similarity_score': score
                    })
            
            response = {
                "question": question,
                "relevant_chunks_found": len(relevant_chunks),
                "chunks_used": relevant_chunks
            }
            
            if relevant_chunks:
                # Generate answer using context
                answer = self.llm_service.generate_answer_with_context(question, relevant_chunks)
                response.update({
                    "answer": answer,
                    "source": "knowledge_base",
                    "confidence": "high" if len(relevant_chunks) >= 3 else "medium"
                })
            else:
                # Fallback to direct LLM answer
                answer = self.llm_service.generate_direct_answer(question)
                response.update({
                    "answer": answer,
                    "source": "llm_fallback",
                    "confidence": "low",
                    "note": "No relevant content found in knowledge base. Answer generated using general knowledge."
                })
            
            return response
            
        except Exception as e:
            return {
                "status": "error",
                "error": str(e)
            }
    
    def get_stats(self) -> Dict:
        """Get knowledge base statistics."""
        db_stats = self.vector_db.get_stats()
        return {
            "total_documents": len(set(chunk['document_name'] for chunk in self.vector_db.metadata)),
            "total_chunks": db_stats["total_vectors"],
            "embedding_dimension": db_stats["dimension"],
            "database_size": db_stats["metadata_count"]
        }
    
    def list_documents(self) -> List[str]:
        """List all documents in the knowledge base."""
        return list(set(chunk['document_name'] for chunk in self.vector_db.metadata))