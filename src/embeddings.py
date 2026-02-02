"""
Embedding generation using SentenceTransformers
"""

from sentence_transformers import SentenceTransformer
from typing import List, Union
from config import Config


class EmbeddingGenerator:
    """Generate embeddings using SentenceTransformers"""
    
    def __init__(self, model_name: str = None):
        """
        Initialize embedding model
        
        Args:
            model_name: Model identifier (default from config)
        """
        self.model_name = model_name or Config.EMBEDDING_MODEL
        print(f"Loading embedding model: {self.model_name}")
        # Force CPU device to avoid "meta tensor" errors on some Windows setups
        self.model = SentenceTransformer(self.model_name, device="cpu")
        print(f"[OK] Model loaded")
    
    def encode(self, texts: Union[str, List[str]]) -> Union[List[float], List[List[float]]]:
        """
        Encode text(s) to embeddings
        
        Args:
            texts: Single text or list of texts
            
        Returns:
            Single embedding or list of embeddings
        """
        if isinstance(texts, str):
            return self.model.encode(texts).tolist()
        else:
            return self.model.encode(texts).tolist()
    
    def encode_single(self, text: str) -> List[float]:
        """
        Encode a single text to embedding
        
        Args:
            text: Text to encode
            
        Returns:
            Embedding vector
        """
        return self.model.encode(text).tolist()
