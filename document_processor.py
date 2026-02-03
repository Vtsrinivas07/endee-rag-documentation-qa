"""
Document Processor
Handles loading, chunking, and embedding of documents
"""
from pathlib import Path
from typing import List, Dict
import hashlib
from sentence_transformers import SentenceTransformer


class DocumentChunk:
    """Represents a chunk of a document with metadata"""
    
    def __init__(self, text: str, source: str, chunk_id: int, metadata: Dict = None):
        self.text = text
        self.source = source
        self.chunk_id = chunk_id
        self.metadata = metadata or {}
        self.id = self._generate_id()
    
    def _generate_id(self) -> str:
        """Generate unique ID for the chunk"""
        content = f"{self.source}_{self.chunk_id}_{self.text[:50]}"
        return hashlib.md5(content.encode()).hexdigest()
    
    def to_dict(self) -> Dict:
        """Convert to dictionary"""
        return {
            "id": self.id,
            "text": self.text,
            "source": self.source,
            "chunk_id": self.chunk_id,
            "metadata": self.metadata
        }


class DocumentProcessor:
    """Process documents and create chunks for vector storage"""
    
    def __init__(self, chunk_size: int = 512, chunk_overlap: int = 50):
        """
        Initialize document processor
        
        Args:
            chunk_size: Maximum characters per chunk
            chunk_overlap: Number of overlapping characters between chunks
        """
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.embedding_model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')
    
    def load_file(self, file_path: str) -> str:
        """Load text content from a file"""
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    
    def chunk_text(self, text: str) -> List[str]:
        """
        Split text into overlapping chunks
        
        Args:
            text: Input text to chunk
            
        Returns:
            List of text chunks
        """
        if len(text) <= self.chunk_size:
            return [text]
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + self.chunk_size
            
            # If not the last chunk, try to break at a sentence or word boundary
            if end < len(text):
                # Try to break at period + space
                last_period = text.rfind('. ', start, end)
                if last_period != -1 and last_period > start + self.chunk_size // 2:
                    end = last_period + 2
                else:
                    # Try to break at space
                    last_space = text.rfind(' ', start, end)
                    if last_space != -1 and last_space > start + self.chunk_size // 2:
                        end = last_space + 1
            
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            
            # Move start position with overlap
            start = end - self.chunk_overlap
        
        return chunks
    
    def process_file(self, file_path: str) -> List[DocumentChunk]:
        """
        Process a file and create document chunks
        
        Args:
            file_path: Path to the file to process
            
        Returns:
            List of DocumentChunk objects
        """
        file_path_obj = Path(file_path)
        
        # Load file content
        text = self.load_file(file_path)
        
        # Extract metadata
        metadata = {
            "file_name": file_path_obj.name,
            "file_type": file_path_obj.suffix,
            "file_size": len(text)
        }
        
        # Chunk the text
        text_chunks = self.chunk_text(text)
        
        # Create DocumentChunk objects
        doc_chunks = []
        for i, chunk_text in enumerate(text_chunks):
            chunk = DocumentChunk(
                text=chunk_text,
                source=str(file_path_obj),
                chunk_id=i,
                metadata=metadata
            )
            doc_chunks.append(chunk)
        
        return doc_chunks
    
    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """
        Generate embeddings for a list of texts
        
        Args:
            texts: List of text strings
            
        Returns:
            List of embedding vectors
        """
        embeddings = self.embedding_model.encode(texts, show_progress_bar=False)
        return embeddings.tolist()
    
    def embed_chunk(self, chunk: DocumentChunk) -> List[float]:
        """
        Generate embedding for a single chunk
        
        Args:
            chunk: DocumentChunk object
            
        Returns:
            Embedding vector
        """
        return self.embed_texts([chunk.text])[0]
