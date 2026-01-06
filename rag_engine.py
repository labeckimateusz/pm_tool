from langchain_text_splitters import RecursiveCharacterTextSplitter
from sentence_transformers import SentenceTransformer
import torch
import pandas as pd
import numpy as np

class RAGEngine:
    def __init__(self, model_name="all-MiniLM-L6-v2"):
        """Initialize RAG Engine with a lightweight local embedding model"""
        try:
            self.model = SentenceTransformer(model_name)
            self.device = "cuda" if torch.cuda.is_available() else "cpu"
            self.model.to(self.device)
            print(f"RAG Engine initialized on {self.device}")
        except Exception as e:
            print(f"Failed to load RAG model: {e}")
            self.model = None

    def chunk_text(self, text, chunk_size=500, chunk_overlap=50):
        """Split text into chunks"""
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
            length_function=len,
            separators=["\n\n", "\n", " ", ""]
        )
        chunks = text_splitter.split_text(text)
        return chunks

    def generate_embeddings(self, chunks):
        """Generate embeddings for a list of text chunks"""
        if not self.model:
            return []
        
        # Encode chunks
        embeddings = self.model.encode(chunks, convert_to_tensor=True, show_progress_bar=False)
        return embeddings.cpu().numpy()

    def find_relevant_chunks(self, query, chunk_data, top_k=5):
        """
        Find top_k relevant chunks for a query.
        chunk_data is a list of dicts: {'content': str, 'embedding': numpy_array}
        """
        if not self.model or not chunk_data:
            return []

        query_embedding = self.model.encode(query, convert_to_tensor=True).cpu().numpy()
        
        # Calculate cosine similarity
        results = []
        for item in chunk_data:
            chunk_embedding = item['embedding']
            
            # Cosine similarity: (A . B) / (||A|| * ||B||)
            # Assuming normalized embeddings from sentence-transformers? 
            # all-MiniLM-L6-v2 produces normalized embeddings usually, but let's be safe. 
            
            similarity = np.dot(query_embedding, chunk_embedding) / (np.linalg.norm(query_embedding) * np.linalg.norm(chunk_embedding))
            results.append({
                'content': item['content'],
                'score': float(similarity),
                'id': item.get('id')
            })
            
        # Sort by score descending
        results.sort(key=lambda x: x['score'], reverse=True)
        return results[:top_k]
