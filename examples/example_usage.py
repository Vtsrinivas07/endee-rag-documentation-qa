"""
Example Usage of the Technical Documentation Q&A System

This script demonstrates various ways to use the RAG system:
1. Basic document ingestion
2. Simple queries
3. Advanced queries with different settings
4. Programmatic usage (without CLI)
"""

from document_processor import DocumentProcessor, DocumentChunk
from vector_store import EndeeVectorStore
from rag_engine import RAGEngine
from pathlib import Path


def example_1_basic_ingestion():
    """Example 1: Basic document ingestion"""
    print("="*60)
    print("Example 1: Basic Document Ingestion")
    print("="*60)
    
    # Initialize Endee connection
    vector_store = EndeeVectorStore(base_url="http://localhost:8080")
    
    # Create index
    index_name = "example_docs"
    vector_store.create_index(index_name, dimension=384)
    
    # Process a single document
    processor = DocumentProcessor()
    chunks = processor.process_file("./sample_docs/python_basics.md")
    
    print(f"Processed {len(chunks)} chunks from python_basics.md")
    
    # Insert into Endee
    result = vector_store.insert_documents(index_name, chunks)
    print(f"Inserted {result['total_vectors']} vectors into Endee")
    
    return vector_store, index_name


def example_2_simple_query(vector_store, index_name):
    """Example 2: Simple query"""
    print("\n" + "="*60)
    print("Example 2: Simple Query")
    print("="*60)
    
    # Initialize RAG engine
    rag = RAGEngine(vector_store, index_name, llm_provider="local")
    
    # Ask a question
    query = "What are Python data types?"
    print(f"\nQuery: {query}")
    
    answer = rag.query(query, top_k=3)
    print(f"\nAnswer:\n{answer}")


def example_3_multiple_queries(vector_store, index_name):
    """Example 3: Multiple queries with different settings"""
    print("\n" + "="*60)
    print("Example 3: Multiple Queries")
    print("="*60)
    
    rag = RAGEngine(vector_store, index_name, llm_provider="local")
    
    queries = [
        "How do I create a function in Python?",
        "What is a for loop?",
        "Explain Python lists",
    ]
    
    for i, query in enumerate(queries, 1):
        print(f"\n{i}. Query: {query}")
        answer = rag.query(query, top_k=2)
        print(f"Answer preview: {answer[:200]}...")


def example_4_direct_vector_search():
    """Example 4: Direct vector search (no RAG)"""
    print("\n" + "="*60)
    print("Example 4: Direct Vector Search")
    print("="*60)
    
    vector_store = EndeeVectorStore(base_url="http://localhost:8080")
    
    # Search directly
    query = "machine learning algorithms"
    results = vector_store.search("tech_docs", query, top_k=3)
    
    print(f"\nSearching for: '{query}'")
    print(f"Found {len(results)} results:\n")
    
    for i, result in enumerate(results, 1):
        metadata = result.get("metadata", {})
        score = result.get("score", 0)
        text = metadata.get("text", "")[:150]
        
        print(f"{i}. Score: {score:.3f}")
        print(f"   Text: {text}...")
        print(f"   Source: {metadata.get('source', 'Unknown')}")
        print()


def example_5_custom_chunking():
    """Example 5: Custom chunking parameters"""
    print("\n" + "="*60)
    print("Example 5: Custom Chunking")
    print("="*60)
    
    # Create processor with custom chunk size
    processor = DocumentProcessor(chunk_size=256, chunk_overlap=30)
    
    # Process with custom settings
    chunks = processor.process_file("./sample_docs/vector_databases.md")
    
    print(f"Created {len(chunks)} chunks with custom settings")
    print(f"Chunk size: 256, Overlap: 30")
    
    # Show first chunk
    if chunks:
        print(f"\nFirst chunk preview:")
        print(f"Text: {chunks[0].text[:200]}...")
        print(f"Source: {chunks[0].source}")
        print(f"Chunk ID: {chunks[0].chunk_id}")


def example_6_list_indexes():
    """Example 6: List all indexes"""
    print("\n" + "="*60)
    print("Example 6: List All Indexes")
    print("="*60)
    
    vector_store = EndeeVectorStore(base_url="http://localhost:8080")
    
    indexes = vector_store.list_indexes()
    print(f"Found {len(indexes)} indexes:\n")
    
    for idx in indexes:
        print(f"  - {idx}")
        try:
            info = vector_store.get_index_info(idx)
            print(f"    Dimension: {info.get('dimension')}")
            print(f"    Metric: {info.get('metric')}")
            print(f"    Vectors: {info.get('vector_count', 'N/A')}")
        except:
            pass


def example_7_batch_processing():
    """Example 7: Batch process multiple documents"""
    print("\n" + "="*60)
    print("Example 7: Batch Processing")
    print("="*60)
    
    vector_store = EndeeVectorStore(base_url="http://localhost:8080")
    processor = DocumentProcessor()
    
    # Get all markdown files
    docs_dir = Path("./sample_docs")
    md_files = list(docs_dir.glob("*.md"))
    
    print(f"Processing {len(md_files)} documents in batch...\n")
    
    all_chunks = []
    for file_path in md_files:
        chunks = processor.process_file(str(file_path))
        all_chunks.extend(chunks)
        print(f"  - {file_path.name}: {len(chunks)} chunks")
    
    print(f"\nTotal chunks: {len(all_chunks)}")
    
    # Create new index for batch
    index_name = "batch_example"
    try:
        vector_store.create_index(index_name, dimension=384)
        result = vector_store.insert_documents(index_name, all_chunks)
        print(f"Batch inserted {result['total_vectors']} vectors in {result['batches']} batches")
    except Exception as e:
        print(f"Note: {e}")


def main():
    """Run all examples"""
    print("\n" + "="*70)
    print(" "*15 + "RAG System Usage Examples")
    print("="*70)
    
    try:
        # Example 1: Basic ingestion
        vector_store, index_name = example_1_basic_ingestion()
        
        # Example 2: Simple query
        example_2_simple_query(vector_store, index_name)
        
        # Example 3: Multiple queries
        example_3_multiple_queries(vector_store, index_name)
        
        # Example 4: Direct search
        example_4_direct_vector_search()
        
        # Example 5: Custom chunking
        example_5_custom_chunking()
        
        # Example 6: List indexes
        example_6_list_indexes()
        
        # Example 7: Batch processing
        example_7_batch_processing()
        
        print("\n" + "="*70)
        print(" "*20 + "Examples Completed!")
        print("="*70)
        
    except ConnectionError as e:
        print(f"\n❌ Error: {e}")
        print("Make sure Endee is running: docker-compose up -d")
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")


if __name__ == "__main__":
    main()
