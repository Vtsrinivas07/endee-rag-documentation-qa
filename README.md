# Technical Documentation Q&A System using RAG with Endee

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.8%2B-blue)
![Endee](https://img.shields.io/badge/vector_db-Endee-green)

A production-ready Retrieval Augmented Generation (RAG) system that enables intelligent question-answering over technical documentation using [Endee](https://github.com/EndeeLabs/endee) as the vector database backend.

## 📋 Table of Contents
- [Project Overview](#project-overview)
- [Problem Statement](#problem-statement)
- [System Architecture](#system-architecture)
- [How Endee is Used](#how-endee-is-used)
- [Features](#features)
- [Prerequisites](#prerequisites)
- [Setup Instructions](#setup-instructions)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [Technical Details](#technical-details)
- [Performance Considerations](#performance-considerations)
- [Future Enhancements](#future-enhancements)
- [Contributing](#contributing)
- [License](#license)

## 🎯 Project Overview

This project implements a **Retrieval Augmented Generation (RAG) system** that allows users to ask natural language questions about technical documentation and receive accurate, context-aware answers. The system uses:

- **Endee** - High-performance open-source vector database for storing and retrieving document embeddings
- **Sentence Transformers** - For generating semantic embeddings of documents and queries
- **LLM Integration** (Optional) - OpenAI or Anthropic for generating natural language answers

The system demonstrates how vector databases enable semantic search capabilities that go far beyond traditional keyword matching, making it ideal for documentation search, knowledge bases, and technical support systems.

## 🔍 Problem Statement

### The Challenge
Organizations accumulate vast amounts of technical documentation (API docs, guides, wikis, etc.), but finding relevant information quickly is difficult:

- **Keyword search limitations**: Traditional search requires exact keyword matches
- **Context understanding**: Difficult to find conceptually related information
- **Information overload**: Users waste time reading through irrelevant documents
- **Knowledge fragmentation**: Information scattered across multiple sources

### The Solution
Our RAG system solves these problems by:

1. **Semantic Understanding**: Understands the meaning behind queries, not just keywords
2. **Intelligent Retrieval**: Finds the most relevant document chunks using vector similarity
3. **Contextual Answers**: Provides precise answers with source citations
4. **Scalable Architecture**: Handles large documentation sets efficiently with Endee

## 🏗️ System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         User Interface                          │
│                     (CLI / Query System)                        │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                        RAG Engine                               │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  1. Query Embedding         (Sentence Transformers)      │  │
│  │  2. Vector Search           (Endee API)                  │  │
│  │  3. Context Formatting                                   │  │
│  │  4. Answer Generation       (OpenAI/Anthropic/Local)     │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────┬────────────────────────────────────────┘
                         │
          ┌──────────────┼──────────────┐
          ▼              ▼              ▼
┌─────────────────┐ ┌─────────────┐ ┌──────────────────┐
│ Document        │ │   Endee     │ │  Embedding       │
│ Processor       │ │   Vector    │ │  Model           │
│                 │ │   Database  │ │  (all-MiniLM)    │
│ - Load Files    │ │             │ │                  │
│ - Chunk Text    │ │ - Index     │ │ - 384 dims       │
│ - Create Meta   │ │ - Search    │ │ - Fast inference │
└─────────────────┘ │ - Insert    │ └──────────────────┘
                    │ - HNSW      │
                    └─────────────┘
                         │
                         ▼
                    ┌─────────────┐
                    │  Docker     │
                    │  Container  │
                    │  (Port 8080)│
                    └─────────────┘
```

### Data Flow

#### Ingestion Pipeline
```
Documents → Load → Chunk → Embed → Store in Endee
   .md        │      │       │          │
   .txt       │   512 char  384d     Index: tech_docs
              │   chunks    vectors   Metric: cosine
```

#### Query Pipeline
```
User Query → Embed → Search Endee → Retrieve Top-K → Format Context → LLM → Answer
   "What      384d    Similarity     5 chunks         Prepare         GPT/    User
   is RAG?"   vector  Search         (cosine)         Prompt          Claude
```

## 🔧 How Endee is Used

### Why Endee?

Endee is a high-performance, open-source vector database that provides:
- **Speed**: SIMD-optimized (AVX2/AVX512/NEON) for fast similarity search
- **Simplicity**: RESTful API that's easy to integrate
- **Scalability**: Handles millions of vectors efficiently
- **Open Source**: Apache 2.0 licensed, no vendor lock-in

### Endee Integration Points

#### 1. **Index Creation**
```python
# Create vector index with 384 dimensions (matching our embedding model)
POST /api/v1/index/create
{
    "name": "tech_docs",
    "dimension": 384,
    "metric": "cosine"
}
```

#### 2. **Vector Insertion**
```python
# Insert document chunks with embeddings and metadata
POST /api/v1/vector/upsert/tech_docs
{
    "vectors": [
        {
            "id": "doc1_chunk0",
            "values": [0.123, -0.456, ...],  # 384-dimensional embedding
            "metadata": {
                "text": "Python is a programming language...",
                "source": "python_basics.md",
                "chunk_id": 0
            }
        }
    ]
}
```

#### 3. **Similarity Search**
```python
# Search for top-K most similar documents
POST /api/v1/vector/search/tech_docs
{
    "vector": [0.234, -0.567, ...],  # Query embedding
    "topK": 5,
    "includeMetadata": true
}

# Returns:
{
    "matches": [
        {
            "id": "doc1_chunk0",
            "score": 0.89,  # Cosine similarity
            "metadata": {...}
        }
    ]
}
```

### Endee Configuration

Our system uses Endee with the following configuration:
- **Distance Metric**: Cosine similarity (best for text embeddings)
- **Vector Dimension**: 384 (sentence-transformers/all-MiniLM-L6-v2)
- **Index Type**: HNSW (Hierarchical Navigable Small World) for fast ANN search
- **Deployment**: Docker container for easy setup and portability

## ✨ Features

- ✅ **Semantic Search**: Find documents based on meaning, not just keywords
- ✅ **Document Chunking**: Intelligent text splitting with overlap for context preservation
- ✅ **Multiple Formats**: Supports Markdown (.md) and text (.txt) files
- ✅ **Metadata Tracking**: Source file, chunk ID, and custom metadata
- ✅ **Flexible LLM Integration**: Works with OpenAI, Anthropic, or standalone
- ✅ **Interactive CLI**: User-friendly question-answering interface
- ✅ **Docker Deployment**: Easy Endee setup with docker-compose
- ✅ **Batch Processing**: Efficient bulk document ingestion
- ✅ **Source Attribution**: Answers include relevance scores and sources

## 📦 Prerequisites

- **Python 3.8+**
- **Docker and Docker Compose** (for running Endee)
- **4GB RAM minimum** (8GB recommended)
- **Optional**: OpenAI or Anthropic API key for LLM-powered answers

## 🚀 Setup Instructions

### Step 1: Clone the Repository

```bash
git clone <your-repo-url>
cd endee-rag-system
```

### Step 2: Start Endee Vector Database

Start the Endee server using Docker Compose:

```bash
docker-compose up -d
```

Verify Endee is running:
```bash
curl http://localhost:8080/api/v1/index/list
```

### Step 3: Install Python Dependencies

```bash
pip install -r requirements.txt
```

**Note**: The first run will download the sentence-transformers model (~90MB).

### Step 4: (Optional) Configure LLM

For enhanced answers with LLM generation:

**Option A: OpenAI**
```bash
export OPENAI_API_KEY="your-api-key-here"
```

**Option B: Anthropic**
```bash
export ANTHROPIC_API_KEY="your-api-key-here"
```

**Option C: Local Mode** (No API key needed)
- System works in retrieval-only mode without LLM
- Returns relevant document chunks directly

## 💻 Usage

### Quick Start: Ingest & Query

Run the complete pipeline (ingest sample docs + interactive query):

```bash
python main.py --mode both --docs-dir ./sample_docs
```

### Mode Options

#### 1. Ingest Documents Only
```bash
python main.py --mode ingest --docs-dir ./sample_docs --index-name tech_docs
```

#### 2. Query System Only
```bash
python main.py --mode query --index-name tech_docs
```

#### 3. Both (Ingest + Query)
```bash
python main.py --mode both --docs-dir ./sample_docs
```

### Command Line Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `--mode` | `both` | Operation mode: `ingest`, `query`, or `both` |
| `--docs-dir` | `./sample_docs` | Directory containing documents to ingest |
| `--index-name` | `tech_docs` | Name of the Endee index |
| `--endee-url` | `http://localhost:8080` | Endee server URL |
| `--auth-token` | `None` | Endee authentication token (optional) |

### Example Queries

Once in interactive mode:

```
❓ Question: What is Python used for?

🔍 Searching relevant documents...

💡 Answer:
Python is a versatile programming language used for:
- Web development (Django, Flask)
- Data science and machine learning
- Automation and scripting
- Scientific computing

[Sources: python_basics.md (relevance: 0.89), machine_learning.md (relevance: 0.76)]
```

More example queries:
- "How do I create a REST API?"
- "Explain vector databases"
- "What are machine learning types?"
- "How to use embeddings?"

## 📁 Project Structure

```
endee-rag-system/
├── main.py                  # Main entry point and CLI
├── document_processor.py    # Document loading, chunking, embedding
├── vector_store.py          # Endee API integration
├── rag_engine.py           # RAG logic and LLM integration
├── requirements.txt         # Python dependencies
├── docker-compose.yml       # Endee container configuration
├── README.md               # This file
├── .gitignore              # Git ignore rules
├── sample_docs/            # Sample documentation
│   ├── python_basics.md
│   ├── machine_learning.md
│   ├── vector_databases.md
│   └── api_design.md
└── examples/               # Usage examples
    └── example_usage.py
```

## 🔬 Technical Details

### Document Processing

**Chunking Strategy**:
- **Chunk Size**: 512 characters
- **Overlap**: 50 characters (preserves context across boundaries)
- **Boundary Detection**: Breaks at sentence or word boundaries when possible

**Embedding Model**:
- **Model**: `sentence-transformers/all-MiniLM-L6-v2`
- **Dimensions**: 384
- **Performance**: Fast inference, good quality for semantic search
- **Size**: ~90MB

### Vector Search

**Endee Configuration**:
- **Metric**: Cosine similarity (range: -1 to 1)
- **Index**: HNSW (Hierarchical Navigable Small World)
- **Retrieval**: Top-K approximate nearest neighbors

**Search Parameters**:
- Default `top_k`: 5 documents
- Includes metadata in results
- Returns similarity scores

### RAG Pipeline

1. **Query Processing**: Embed user question into 384D vector
2. **Retrieval**: Search Endee for top-K similar chunks
3. **Context Building**: Format retrieved chunks with metadata
4. **Generation** (optional): Pass context to LLM for answer
5. **Response**: Return answer with sources and scores

## ⚡ Performance Considerations

### Endee Performance
- **Search Latency**: <10ms for typical queries
- **Throughput**: 1000+ queries/second
- **Memory**: ~1KB per vector (384 dimensions × 4 bytes)
- **Scaling**: Millions of vectors on commodity hardware

### Optimization Tips
1. **Batch Insertions**: Insert vectors in batches of 100
2. **Appropriate top_k**: Use 3-10 for most queries
3. **Chunking Size**: Balance between context and precision
4. **Index Management**: Separate indexes for different document types

## 🔮 Future Enhancements

- [ ] Multi-modal support (images, code snippets)
- [ ] Advanced filtering (date ranges, document types)
- [ ] Hybrid search (keyword + semantic)
- [ ] Query optimization and caching
- [ ] Web UI for easier interaction
- [ ] Multi-language support
- [ ] Real-time document updates
- [ ] Analytics and usage tracking

## 🤝 Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **Endee Team** - For building an excellent open-source vector database
- **Sentence Transformers** - For high-quality embedding models
- **Hugging Face** - For model hosting and community

## 📧 Contact

For questions or feedback, please open an issue on GitHub.

---

**Built with ❤️ using Endee Vector Database**
