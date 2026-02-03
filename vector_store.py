"""
Endee Vector Store Interface
Handles communication with Endee vector database
"""
import requests
import msgpack
from typing import List, Dict, Optional, Any
from document_processor import DocumentChunk, DocumentProcessor
import json


class EndeeVectorStore:
    """Interface for Endee vector database operations"""
    
    def __init__(self, base_url: str = "http://localhost:8080", auth_token: Optional[str] = None):
        """
        Initialize Endee connection
        
        Args:
            base_url: Base URL of Endee server
            auth_token: Optional authentication token
        """
        self.base_url = base_url.rstrip('/')
        self.auth_token = auth_token
        self.headers = {}
        if auth_token:
            self.headers["Authorization"] = auth_token
        
        # Initialize document processor for embeddings
        self.processor = DocumentProcessor()
        
        # Metadata cache (workaround for Endee not returning metadata)
        self.metadata_cache = {}
        
        # Test connection
        self._test_connection()
    
    def _test_connection(self):
        """Test connection to Endee"""
        try:
            response = requests.get(f"{self.base_url}/api/v1/index/list", headers=self.headers, timeout=5)
            response.raise_for_status()
        except requests.exceptions.RequestException as e:
            raise ConnectionError(f"Failed to connect to Endee at {self.base_url}: {e}")
    
    def create_index(self, index_name: str, dimension: int = 384, metric: str = "cosine") -> Dict:
        """
        Create a new index in Endee
        
        Args:
            index_name: Name of the index
            dimension: Dimension of vectors (default 384 for all-MiniLM-L6-v2)
            metric: Distance metric (cosine, euclidean, dotproduct)
            
        Returns:
            Response from Endee
        """
        # Check if index exists
        try:
            existing = self.get_index_info(index_name)
            print(f"⚠️  Index '{index_name}' already exists, using existing index")
            return existing
        except:
            pass
        
        payload = {
            "index_name": index_name,
            "dim": dimension,
            "space_type": metric
        }
        
        response = requests.post(
            f"{self.base_url}/api/v1/index/create",
            json=payload,
            headers=self.headers
        )
        
        if response.status_code != 200:
            print(f"⚠️  Error creating index: {response.text}")
            print(f"Payload sent: {payload}")
            response.raise_for_status()
        
        # Endee returns text response "Index created successfully", not JSON
        return {"status": "success", "message": response.text}
    
    def get_index_info(self, index_name: str) -> Dict:
        """Get information about an index"""
        response = requests.get(
            f"{self.base_url}/api/v1/index/{index_name}/info",
            headers=self.headers
        )
        response.raise_for_status()
        return response.json()
    
    def list_indexes(self) -> List[str]:
        """List all indexes"""
        response = requests.get(
            f"{self.base_url}/api/v1/index/list",
            headers=self.headers
        )
        response.raise_for_status()
        data = response.json()
        return data.get("indexes", [])
    
    def insert_documents(self, index_name: str, chunks: List[DocumentChunk]) -> Dict:
        """
        Insert document chunks into Endee
        
        Args:
            index_name: Name of the index
            chunks: List of DocumentChunk objects
            
        Returns:
            Response from Endee
        """
        if not chunks:
            return {"status": "no chunks to insert"}
        
        # Generate embeddings for all chunks
        texts = [chunk.text for chunk in chunks]
        embeddings = self.processor.embed_texts(texts)
        
        # Prepare vectors for insertion
        vectors = []
        for chunk, embedding in zip(chunks, embeddings):
            # Store metadata in cache (Endee doesn't return metadata in search)
            metadata_dict = {
                "text": chunk.text,
                "source": chunk.source,
                "chunk_id": chunk.chunk_id
            }
            self.metadata_cache[chunk.id] = metadata_dict
            
            vector = {
                "id": chunk.id,
                "vector": embedding.tolist() if hasattr(embedding, 'tolist') else list(embedding)
            }
            vectors.append(vector)
        
        # Insert in batches if needed
        batch_size = 100
        results = []
        
        for i in range(0, len(vectors), batch_size):
            batch = vectors[i:i + batch_size]
            # Send as array directly (not wrapped in "vectors" key)
            payload = batch
            
            response = requests.post(
                f"{self.base_url}/api/v1/index/{index_name}/vector/insert",
                json=payload,
                headers=self.headers
            )
            response.raise_for_status()
            # Response is just HTTP 200, not JSON
            results.append({"status": response.status_code})
        
        return {"status": "success", "batches": len(results), "total_vectors": len(vectors)}
    
    def search(self, index_name: str, query_text: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """
        Search for similar documents
        
        Args:
            index_name: Name of the index
            query_text: Query text
            top_k: Number of results to return
            
        Returns:
            List of search results with metadata
        """
        # Generate embedding for query
        query_embedding = self.processor.embed_texts([query_text])[0]
        
        payload = {
            "vector": query_embedding,
            "k": top_k
        }
        
        response = requests.post(
            f"{self.base_url}/api/v1/index/{index_name}/search",
            json=payload,
            headers=self.headers
        )
        response.raise_for_status()
        
        # Endee returns msgpack format for search results
        if 'msgpack' in response.headers.get('Content-Type', ''):
            data = msgpack.unpackb(response.content, raw=False)
        else:
            data = response.json()
        
        # Parse the msgpack response format: list of [distance, id, metadata, vector, data]
        matches = []
        if isinstance(data, list):
            for item in data:
                if isinstance(item, list) and len(item) >= 2:
                    vector_id = item[1]
                    # Get metadata from cache (Endee doesn't return it)
                    metadata = self.metadata_cache.get(vector_id, {})
                    
                    matches.append({
                        "id": vector_id,
                        "score": 1.0 - float(item[0]),  # Convert distance to similarity score
                        "metadata": metadata
                    })
        
        return matches
    
    def delete_index(self, index_name: str) -> Dict:
        """Delete an index"""
        response = requests.delete(
            f"{self.base_url}/api/v1/index/{index_name}/delete",
            headers=self.headers
        )
        response.raise_for_status()
        return response.json()
