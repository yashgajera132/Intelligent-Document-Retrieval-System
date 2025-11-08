from openai import OpenAI
from typing import List, Dict
from config import Config

class LLMService:
    """Service for interacting with OpenRouter's LLM."""
    
    def __init__(self):
        self.config = Config()
        self.client = OpenAI(
            api_key=self.config.OPENROUTER_API_KEY,
            base_url=self.config.OPENROUTER_BASE_URL
        )
    
    def generate_answer_with_context(self, query: str, context_chunks: List[Dict]) -> str:
        """Generate answer using retrieved context chunks."""
        try:
            # Prepare context from chunks
            context = "\n\n".join([chunk['text'] for chunk in context_chunks])
            
            prompt = f"""Based on the following context, please answer the question. If the context doesn't contain enough information to answer the question, say so clearly.

Context:
{context}

Question: {query}

Answer:"""
            
            response = self.client.chat.completions.create(
                model=self.config.LLM_MODEL,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that answers questions based on provided context. Be accurate and concise."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=self.config.MAX_TOKENS,
                temperature=self.config.TEMPERATURE,
                extra_headers={
                    "HTTP-Referer": "https://github.com/your-repo",
                    "X-Title": "Document Retrieval System"
                }
            )
            
            return response.choices[0].message.content.strip()
        except Exception as e:
            raise Exception(f"Error generating answer with context: {str(e)}")
    
    def generate_direct_answer(self, query: str) -> str:
        """Generate direct answer without context (fallback)."""
        try:
            response = self.client.chat.completions.create(
                model=self.config.LLM_MODEL,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant. Answer the user's question to the best of your knowledge."},
                    {"role": "user", "content": query}
                ],
                max_tokens=self.config.MAX_TOKENS,
                temperature=self.config.TEMPERATURE,
                extra_headers={
                    "HTTP-Referer": "https://github.com/your-repo",
                    "X-Title": "Document Retrieval System"
                }
            )
            
            return response.choices[0].message.content.strip()
        except Exception as e:
            raise Exception(f"Error generating direct answer: {str(e)}")