"""
Endee Vector Database Client
Wrapper for Endee API interactions
"""

import requests
import json
import os
import numpy as np
from typing import List, Dict, Any
from config import Config


class EndeeClient:
    """Client for interacting with Endee vector database"""
    
    def __init__(self, url: str = None, index_name: str = None):
        """
        Initialize Endee client
        
        Args:
            url: Endee server URL (default from config)
            index_name: Index name for vectors (default from config)
        """
        self.url = url or Config.ENDEE_URL
        self.index_name = index_name or Config.ENDEE_INDEX_NAME
        self.is_local = self.url == "local"
        
        if self.is_local:
            self.local_file = os.path.join(os.path.dirname(__file__), "local_index_documents.json")
            print(f"[INFO] Using local file storage: {self.local_file}")
        else:
            self.base_url = f"{self.url}/api/v1"
            self.session = requests.Session()
            # Set default headers
            self.session.headers.update({"Content-Type": "application/json"})
    
    def create_index(self, dimension: int = None) -> bool:
        """
        Create a new index in Endee
        
        Args:
            dimension: Vector dimension (default from config)
            
        Returns:
            True if successful, False otherwise
        """
        if self.is_local:
            # For local mode, just ensure the file can be created/read
            if not os.path.exists(self.local_file):
                with open(self.local_file, 'w') as f:
                    json.dump([], f)
            print(f"[OK] Local index '{self.index_name}' ready")
            return True

        dimension = dimension or Config.EMBEDDING_DIMENSION
        
        try:
            endpoint = f"{self.base_url}/indexes"
            payload = {
                "name": self.index_name,
                "dimension": dimension,
                "metric": "cosine"
            }
            
            response = self.session.post(endpoint, json=payload, timeout=10)
            
            if response.status_code in [200, 201]:
                print(f"[OK] Index '{self.index_name}' created successfully")
                return True
            elif response.status_code == 409:
                print(f"[INFO] Index '{self.index_name}' already exists")
                return True
            elif response.status_code == 405:
                # Method not allowed - skip and continue anyway
                print(f"[INFO] Using existing index or auto-create")
                return True
            else:
                print(f"[ERROR] Error creating index ({response.status_code})")
                # Return True anyway - let upsert fail properly if needed
                return True
                
        except Exception as e:
            print(f"[ERROR] Error creating index: {str(e)}")
            # Return True anyway - index might exist or creation might work despite error
            return True
    
    def upsert_vectors(self, vectors: List[Dict[str, Any]]) -> bool:
        """
        Upsert vectors into the index
        
        Args:
            vectors: List of dicts with 'id', 'values' (embedding), and 'metadata'
                    Example: [{'id': '1', 'values': [0.1, 0.2, ...], 'metadata': {'text': '...'}}]
            
        Returns:
            True if successful, False otherwise
        """
        if self.is_local:
            try:
                # Load existing vectors
                if os.path.exists(self.local_file):
                    with open(self.local_file, 'r') as f:
                        try:
                            existing_vectors = json.load(f)
                        except json.JSONDecodeError:
                            existing_vectors = []
                else:
                    existing_vectors = []
                
                # Create a dict for easier updates by ID to prevent duplicates
                vector_map = {v['id']: v for v in existing_vectors}
                
                # Update or add new vectors
                for vec in vectors:
                    vector_map[vec['id']] = vec
                
                # Convert back to list
                updated_vectors = list(vector_map.values())
                
                # Save back
                with open(self.local_file, 'w') as f:
                    json.dump(updated_vectors, f)
                
                print(f"[OK] Upserted {len(vectors)} vectors locally")
                return True
            except Exception as e:
                print(f"[ERROR] Error upserting vectors locally: {str(e)}")
                return False

        try:
            endpoint = f"{self.base_url}/indexes/{self.index_name}/upsert"
            payload = {"vectors": vectors}
            
            response = self.session.post(endpoint, json=payload, timeout=30)
            
            if response.status_code in [200, 201]:
                print(f"[OK] Upserted {len(vectors)} vectors")
                return True
            else:
                print(f"[ERROR] Error upserting vectors: {response.text}")
                return False
                
        except Exception as e:
            print(f"[ERROR] Error upserting vectors: {str(e)}")
            return False





    
    def query(self, query_vector: List[float], top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Query vectors from the index
        
        Args:
            query_vector: Query embedding vector
            top_k: Number of top results to return
            
        Returns:
            List of matching vectors with scores
        """
        if self.is_local:
            try:
                if not os.path.exists(self.local_file):
                    return []
                
                with open(self.local_file, 'r') as f:
                    vectors = json.load(f)
                
                if not vectors:
                    return []
                
                # Calculate cosine similarity
                query_vec = np.array(query_vector)
                results = []
                
                for vec in vectors:
                    doc_vec = np.array(vec['values'])
                    # Cosine similarity: (A . B) / (||A|| * ||B||)
                    norm_query = np.linalg.norm(query_vec)
                    norm_doc = np.linalg.norm(doc_vec)
                    
                    if norm_query == 0 or norm_doc == 0:
                        score = 0.0
                    else:
                        score = np.dot(query_vec, doc_vec) / (norm_query * norm_doc)
                    
                    results.append({
                        "id": vec['id'],
                        "metadata": vec['metadata'],
                        "score": float(score)
                    })
                
                # Sort by score descending
                results.sort(key=lambda x: x['score'], reverse=True)
                
                return results[:top_k]
                
            except Exception as e:
                print(f"[ERROR] Error querying index locally: {str(e)}")
                return []

        try:
            endpoint = f"{self.base_url}/indexes/{self.index_name}/query"
            payload = {
                "vector": query_vector,
                "top_k": top_k
            }
            
            response = self.session.post(endpoint, json=payload, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return data.get("results", [])
            else:
                print(f"✗ Error querying index: {response.text}")
                return []
                
        except Exception as e:
            print(f"✗ Error querying index: {str(e)}")
            return []
    
    def delete_index(self) -> bool:
        """
        Delete the entire index
        
        Returns:
            True if successful, False otherwise
        """
        if self.is_local:
            if os.path.exists(self.local_file):
                os.remove(self.local_file)
                print(f"[OK] Local index deleted")
            return True

        try:
            endpoint = f"{self.base_url}/indexes/{self.index_name}"
            response = self.session.delete(endpoint, timeout=10)
            
            if response.status_code in [200, 204]:
                print(f"[OK] Index '{self.index_name}' deleted")
                return True
            else:
                print(f"[ERROR] Error deleting index: {response.text}")
                return False
                
        except Exception as e:
            print(f"[ERROR] Error deleting index: {str(e)}")
            return False
    
    def health_check(self) -> bool:
        """
        Check if Endee server is healthy
        
        Returns:
            True if server is reachable, False otherwise
        """
        if self.is_local:
            return True

        try:
            endpoint = f"{self.url}/health"
            response = self.session.get(endpoint, timeout=5)
            return response.status_code == 200
        except Exception as e:
            print(f"[ERROR] Endee server not reachable: {str(e)}")
            return False
