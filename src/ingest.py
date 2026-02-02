"""
Document ingestion pipeline
Loads documents, chunks them, and stores embeddings in Endee
"""

import os
from typing import List, Dict, Any
from embeddings import EmbeddingGenerator
from endee_client import EndeeClient
from config import Config


class DocumentProcessor:
    """Process and chunk documents"""
    
    def __init__(self, chunk_size: int = None, chunk_overlap: int = None):
        """
        Initialize document processor
        
        Args:
            chunk_size: Size of each chunk
            chunk_overlap: Overlap between chunks
        """
        self.chunk_size = chunk_size or Config.CHUNK_SIZE
        self.chunk_overlap = chunk_overlap or Config.CHUNK_OVERLAP
    
    def load_documents(self, directory: str) -> Dict[str, str]:
        """
        Load all text documents from directory
        
        Args:
            directory: Path to documents directory
            
        Returns:
            Dictionary of {filename: content}
        """
        documents = {}
        
        if not os.path.exists(directory):
            print(f"[ERROR] Directory not found: {directory}")
            return documents
        
        for filename in os.listdir(directory):
            if filename.endswith(".txt"):
                filepath = os.path.join(directory, filename)
                try:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        content = f.read()
                        documents[filename] = content
                        print(f"[OK] Loaded {filename}")
                except Exception as e:
                    print(f"[ERROR] Error loading {filename}: {str(e)}")
        
        return documents
    
    def chunk_text(self, text: str, doc_name: str) -> List[Dict[str, Any]]:
        """
        Split text into chunks with overlap
        
        Args:
            text: Text to chunk
            doc_name: Name of the document
            
        Returns:
            List of chunks with metadata
        """
        chunks = []
        step = self.chunk_size - self.chunk_overlap
        
        for i in range(0, len(text), step):
            chunk_text = text[i:i + self.chunk_size]
            
            if len(chunk_text.strip()) > 0:
                chunks.append({
                    "text": chunk_text,
                    "doc_name": doc_name,
                    "chunk_index": len(chunks)
                })
        
        return chunks
    
    def process_documents(self, directory: str) -> List[Dict[str, Any]]:
        """
        Load and chunk all documents
        
        Args:
            directory: Path to documents directory
            
        Returns:
            List of all chunks
        """
        documents = self.load_documents(directory)
        all_chunks = []
        
        for doc_name, content in documents.items():
            chunks = self.chunk_text(content, doc_name)
            all_chunks.extend(chunks)
            print(f"[OK] Created {len(chunks)} chunks from {doc_name}")
        
        return all_chunks


class Ingester:
    """Ingest documents into Endee"""
    
    def __init__(self):
        """Initialize ingester with clients"""
        self.endee_client = EndeeClient()
        self.embedding_generator = EmbeddingGenerator()
        self.processor = DocumentProcessor()
    
    def ingest(self, directory: str) -> bool:
        """
        Full ingestion pipeline
        
        Args:
            directory: Path to documents directory
            
        Returns:
            True if successful
        """
        print("\n" + "="*60)
        print("DOCUMENT INGESTION PIPELINE")
        print("="*60 + "\n")
        
        # Step 1: Health check
        print("Step 1: Checking Endee server...")
        if not self.endee_client.health_check():
            print("[ERROR] Endee server not reachable. Make sure it's running.")
            return False
        print("[OK] Endee server is healthy\n")
        
        # Step 2: Create index
        print("Step 2: Creating index...")
        if not self.endee_client.create_index():
            print("[ERROR] Failed to create index")
            return False
        print()
        
        # Step 3: Process documents
        print("Step 3: Processing documents...")
        chunks = self.processor.process_documents(directory)
        if not chunks:
            print("[ERROR] No documents found")
            return False
        print(f"[OK] Total chunks: {len(chunks)}\n")
        
        # Step 4: Generate embeddings
        print("Step 4: Generating embeddings...")
        texts = [chunk["text"] for chunk in chunks]
        embeddings = self.embedding_generator.encode(texts)
        print(f"[OK] Generated {len(embeddings)} embeddings\n")
        
        # Step 5: Upsert to Endee
        print("Step 5: Storing vectors in Endee...")
        vectors = []
        for idx, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
            vector = {
                "id": str(idx),
                "values": embedding,
                "metadata": {
                    "text": chunk["text"],
                    "doc_name": chunk["doc_name"],
                    "chunk_index": chunk["chunk_index"]
                }
            }
            vectors.append(vector)
        
        if not self.endee_client.upsert_vectors(vectors):
            print("[ERROR] Failed to upsert vectors")
            return False
        
        print("\n" + "="*60)
        print("[OK] INGESTION COMPLETE")
        print("="*60 + "\n")
        return True


if __name__ == "__main__":
    ingester = Ingester()
    docs_path = os.path.join(os.path.dirname(__file__), "..", "data", "documents")
    ingester.ingest(docs_path)
