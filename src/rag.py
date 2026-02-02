"""
RAG (Retrieval Augmented Generation) Pipeline
Combines document retrieval with LLM generation
"""

from typing import List, Dict, Tuple
from embeddings import EmbeddingGenerator
from endee_client import EndeeClient
from llm import get_llm
from config import Config


class RAGPipeline:
    """Complete RAG pipeline: retrieve + generate"""
    
    def __init__(self):
        """Initialize RAG pipeline components"""
        self.embedding_generator = EmbeddingGenerator()
        self.endee_client = EndeeClient()
        self.llm = get_llm()
        self.top_k = Config.TOP_K_CHUNKS
    
    def retrieve(self, query: str) -> List[Dict]:
        """
        Retrieve relevant documents from Endee
        
        Args:
            query: User query
            
        Returns:
            List of retrieved chunks with metadata and scores
        """
        # Embed the query
        query_embedding = self.embedding_generator.encode_single(query)
        
        # Search in Endee
        results = self.endee_client.query(query_embedding, top_k=self.top_k)
        
        return results
    
    def format_context(self, retrieved_chunks: List[Dict]) -> str:
        """
        Format retrieved chunks into context string
        
        Args:
            retrieved_chunks: Retrieved chunks from Endee
            
        Returns:
            Formatted context string
        """
        if not retrieved_chunks:
            return ""
        
        context_parts = []
        
        for idx, chunk in enumerate(retrieved_chunks, 1):
            # Extract metadata
            metadata = chunk.get("metadata", {})
            text = metadata.get("text", "")
            doc_name = metadata.get("doc_name", "Unknown")
            score = chunk.get("score", 0)
            
            # Format chunk with source information
            context_parts.append(f"[Source {idx}: {doc_name}]\n{text}")
        
        return "\n\n---\n\n".join(context_parts)
    
    def query(self, query: str) -> Dict:
        """
        Full RAG query: retrieve and generate
        
        Args:
            query: User query
            
        Returns:
            Dictionary with query, context, and generated answer
        """
        # Step 1: Retrieve relevant chunks
        retrieved = self.retrieve(query)
        
        # Step 2: Format context
        context = self.format_context(retrieved)
        
        # Step 3: Generate answer using LLM
        if context:
            answer = self.llm.generate(query, context)
        else:
            answer = "No relevant documents found in the database. Please rephrase your question or add more documents."
        
        # Return structured result
        return {
            "query": query,
            "context": context,
            "answer": answer,
            "num_sources": len(retrieved)
        }
    
    def query_with_streaming(self, query: str):
        """
        Generator for streaming RAG results (useful for UI)
        
        Args:
            query: User query
            
        Yields:
            Status updates and final result
        """
        yield {"status": "retrieving", "message": "Retrieving relevant documents..."}
        
        retrieved = self.retrieve(query)
        context = self.format_context(retrieved)
        
        yield {"status": "retrieved", "context": context, "num_sources": len(retrieved)}
        yield {"status": "generating", "message": "Generating answer..."}
        
        if context:
            answer = self.llm.generate(query, context)
        else:
            answer = "No relevant documents found in the database. Please rephrase your question or add more documents."
        
        yield {
            "status": "complete",
            "query": query,
            "context": context,
            "answer": answer,
            "num_sources": len(retrieved)
        }


if __name__ == "__main__":
    # Test RAG pipeline
    rag = RAGPipeline()
    
    # Example query
    result = rag.query("What is the main topic of the documents?")
    
    print("\n" + "="*60)
    print("RAG RESULT")
    print("="*60)
    print(f"Query: {result['query']}")
    print(f"\nNumber of sources: {result['num_sources']}")
    print(f"\nContext:\n{result['context'][:200]}...")
    print(f"\nAnswer:\n{result['answer']}")
    print("="*60 + "\n")
