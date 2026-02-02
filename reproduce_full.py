
import os
import sys

# Add src to path
sys.path.insert(0, "src")

print("Importing modules...")
try:
    from config import Config
    print("Config imported")
    from embeddings import EmbeddingGenerator
    print("EmbeddingGenerator imported")
    from llm import get_llm
    print("LLM imported")
    from rag import RAGPipeline
    print("RAGPipeline imported")
    
    print("Initializing RAG Pipeline...")
    rag = RAGPipeline()
    print("RAG Pipeline initialized successfully!")
    
except Exception as e:
    print(f"ERROR: {e}")
    import traceback
    traceback.print_exc()
