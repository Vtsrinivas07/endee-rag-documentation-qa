# Testing Guide

## Quick Start Testing

### 1. Test Endee Connection
```bash
# Start Endee
docker-compose up -d

# Test API endpoint
curl http://localhost:8080/api/v1/index/list
```

Expected output:
```json
{"indexes": []}
```

### 2. Test Document Ingestion
```bash
python main.py --mode ingest --docs-dir ./sample_docs
```

Expected output:
```
🚀 Starting Technical Documentation Q&A System
📍 Endee URL: http://localhost:8080
✅ Connected to Endee
📁 Processing documents from: ./sample_docs
📄 Found 4 documents
✅ Created X chunks from documents
✅ Successfully ingested X chunks into Endee
```

### 3. Test Query System
```bash
python main.py --mode query --index-name tech_docs
```

Try these test queries:
- "What is Python?"
- "Explain machine learning"
- "What are vector databases?"

## Unit Testing

### Test Document Processor
```python
from document_processor import DocumentProcessor

def test_chunking():
    processor = DocumentProcessor(chunk_size=100, chunk_overlap=10)
    text = "a" * 250
    chunks = processor.chunk_text(text)
    
    assert len(chunks) > 1
    assert all(len(chunk) <= 100 for chunk in chunks)
    print("✅ Chunking test passed")

test_chunking()
```

### Test Embedding Generation
```python
from document_processor import DocumentProcessor

def test_embeddings():
    processor = DocumentProcessor()
    texts = ["Python is great", "Machine learning is powerful"]
    embeddings = processor.embed_texts(texts)
    
    assert len(embeddings) == 2
    assert len(embeddings[0]) == 384
    print("✅ Embedding test passed")

test_embeddings()
```

### Test Vector Store
```python
from vector_store import EndeeVectorStore

def test_vector_store():
    store = EndeeVectorStore("http://localhost:8080")
    
    # Create test index
    index_name = "test_index"
    result = store.create_index(index_name, dimension=384)
    
    # List indexes
    indexes = store.list_indexes()
    assert index_name in indexes
    
    # Clean up
    store.delete_index(index_name)
    print("✅ Vector store test passed")

test_vector_store()
```

## Integration Testing

### End-to-End RAG Test
```python
from document_processor import DocumentProcessor, DocumentChunk
from vector_store import EndeeVectorStore
from rag_engine import RAGEngine

def test_e2e_rag():
    # Setup
    vector_store = EndeeVectorStore("http://localhost:8080")
    processor = DocumentProcessor()
    
    # Create index
    index_name = "e2e_test"
    vector_store.create_index(index_name, dimension=384)
    
    # Create test document
    test_chunk = DocumentChunk(
        text="Python is a programming language",
        source="test.md",
        chunk_id=0
    )
    
    # Insert
    vector_store.insert_documents(index_name, [test_chunk])
    
    # Query
    rag = RAGEngine(vector_store, index_name, llm_provider="local")
    result = rag.query("What is Python?", top_k=1)
    
    assert "Python" in result
    assert "programming" in result
    
    # Cleanup
    vector_store.delete_index(index_name)
    print("✅ End-to-end RAG test passed")

test_e2e_rag()
```

## Performance Testing

### Test Search Latency
```python
import time
from vector_store import EndeeVectorStore

def test_search_performance():
    store = EndeeVectorStore("http://localhost:8080")
    
    queries = [
        "Python programming",
        "Machine learning",
        "Vector databases",
        "API design"
    ]
    
    latencies = []
    for query in queries:
        start = time.time()
        results = store.search("tech_docs", query, top_k=5)
        latency = (time.time() - start) * 1000  # ms
        latencies.append(latency)
        print(f"Query: '{query}' - Latency: {latency:.2f}ms")
    
    avg_latency = sum(latencies) / len(latencies)
    print(f"\n✅ Average latency: {avg_latency:.2f}ms")
    assert avg_latency < 100  # Should be under 100ms

test_search_performance()
```

### Test Throughput
```python
import time
from vector_store import EndeeVectorStore

def test_throughput():
    store = EndeeVectorStore("http://localhost:8080")
    query = "test query"
    
    num_queries = 100
    start = time.time()
    
    for _ in range(num_queries):
        store.search("tech_docs", query, top_k=5)
    
    duration = time.time() - start
    qps = num_queries / duration
    
    print(f"✅ Throughput: {qps:.2f} queries/second")
    assert qps > 10  # Should handle at least 10 QPS

test_throughput()
```

## Manual Testing Checklist

### Setup
- [ ] Docker is installed and running
- [ ] Python 3.8+ is installed
- [ ] All dependencies are installed
- [ ] Endee container is running

### Document Ingestion
- [ ] Can process .md files
- [ ] Can process .txt files
- [ ] Chunks are created correctly
- [ ] Embeddings are generated
- [ ] Vectors are inserted into Endee
- [ ] Metadata is preserved

### Query System
- [ ] Can ask questions interactively
- [ ] Returns relevant results
- [ ] Shows source attribution
- [ ] Displays relevance scores
- [ ] Handles empty queries gracefully
- [ ] Can exit cleanly

### Edge Cases
- [ ] Empty documents
- [ ] Very long documents
- [ ] Special characters
- [ ] Non-English text (if supported)
- [ ] Duplicate documents
- [ ] Missing index
- [ ] Endee connection failure

## Error Testing

### Test Connection Error
```bash
# Stop Endee
docker-compose down

# Try to run system
python main.py --mode query

# Expected: Clear error message about connection
```

### Test Missing Documents
```bash
python main.py --mode ingest --docs-dir ./nonexistent

# Expected: Clear error message about missing directory
```

### Test Invalid Index
```bash
python main.py --mode query --index-name nonexistent_index

# Expected: Clear error message about missing index
```

## Automated Test Suite

Create `test_suite.py`:
```python
import sys

def run_all_tests():
    tests = [
        ("Document Chunking", test_chunking),
        ("Embedding Generation", test_embeddings),
        ("Vector Store", test_vector_store),
        ("End-to-End RAG", test_e2e_rag),
        ("Search Performance", test_search_performance),
        ("Throughput", test_throughput)
    ]
    
    passed = 0
    failed = 0
    
    print("="*60)
    print("Running Test Suite")
    print("="*60)
    
    for name, test_func in tests:
        try:
            print(f"\nRunning: {name}")
            test_func()
            passed += 1
        except Exception as e:
            print(f"❌ Failed: {name}")
            print(f"   Error: {e}")
            failed += 1
    
    print("\n" + "="*60)
    print(f"Results: {passed} passed, {failed} failed")
    print("="*60)
    
    return failed == 0

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
```

Run all tests:
```bash
python test_suite.py
```

## Continuous Integration

### GitHub Actions Example
```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: 3.8
    
    - name: Install dependencies
      run: pip install -r requirements.txt
    
    - name: Start Endee
      run: docker-compose up -d
    
    - name: Wait for Endee
      run: sleep 10
    
    - name: Run tests
      run: python test_suite.py
    
    - name: Stop Endee
      run: docker-compose down
```

## Test Data

### Minimal Test Document
Create `test_docs/test.md`:
```markdown
# Test Document

This is a test document for RAG system.

Python is a programming language.
Machine learning is a subset of AI.
Vector databases store embeddings.
```

Use for testing:
```bash
python main.py --mode both --docs-dir ./test_docs --index-name test
```

## Troubleshooting Tests

### Endee Not Responding
```bash
# Check if container is running
docker ps

# Check logs
docker-compose logs

# Restart
docker-compose restart
```

### Slow Tests
- Check Docker resource allocation
- Verify network connectivity
- Monitor system resources (CPU, memory)

### Failed Assertions
- Verify Endee version compatibility
- Check embedding model is downloaded
- Ensure sufficient disk space for Docker volumes

---

**Run all tests before submitting PR!**
