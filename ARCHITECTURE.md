# System Architecture Diagrams

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                              USER INTERFACE                             │
│                     (Command Line Interface - CLI)                      │
│                                                                         │
│  Commands:                                                              │
│  • python main.py --mode ingest --docs-dir ./sample_docs               │
│  • python main.py --mode query --index-name tech_docs                  │
│  • python main.py --mode both                                          │
└─────────────────────────┬───────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────────────┐
│                            MAIN APPLICATION                             │
│                              (main.py)                                  │
│                                                                         │
│  • Orchestration Logic                                                 │
│  • CLI Argument Parsing                                                │
│  • Error Handling                                                      │
│  • User Interaction Loop                                               │
└──────────┬────────────────────────────────────────────┬─────────────────┘
           │                                            │
           ▼                                            ▼
┌─────────────────────────────┐           ┌──────────────────────────────┐
│   DOCUMENT PROCESSOR        │           │      RAG ENGINE              │
│  (document_processor.py)    │           │    (rag_engine.py)           │
│                             │           │                              │
│  • Load Files (.md, .txt)   │           │  • Query Processing          │
│  • Chunk Text (512 chars)   │           │  • Context Retrieval         │
│  • Generate Embeddings      │           │  • LLM Integration           │
│  • Metadata Extraction      │           │  • Answer Generation         │
└─────────────┬───────────────┘           └──────────────┬───────────────┘
              │                                          │
              │                                          │
              └──────────────┬───────────────────────────┘
                             │
                             ▼
              ┌──────────────────────────────────────────┐
              │        VECTOR STORE INTERFACE            │
              │         (vector_store.py)                │
              │                                          │
              │  • Endee API Client                     │
              │  • Index Management                     │
              │  • Vector Operations                    │
              │  • Search Functionality                 │
              └─────────────┬────────────────────────────┘
                            │
                            ▼
              ┌──────────────────────────────────────────┐
              │         ENDEE VECTOR DATABASE            │
              │        (Docker Container)                │
              │                                          │
              │  • HNSW Index                           │
              │  • Cosine Similarity                    │
              │  • RESTful API (Port 8080)              │
              │  • Persistent Storage                   │
              └──────────────────────────────────────────┘
```

## Data Flow - Document Ingestion

```
 START: User runs ingestion
       │
       ▼
┌─────────────────────────┐
│  Load Documents         │
│  (.md, .txt files)      │
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────┐
│  Read File Contents     │
│  (UTF-8 encoding)       │
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────┐
│  Chunk Text             │
│  • Size: 512 chars      │
│  • Overlap: 50 chars    │
│  • Smart boundaries     │
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────┐
│  Generate Embeddings    │
│  • Model: all-MiniLM    │
│  • Dimension: 384       │
│  • Batch processing     │
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────┐
│  Prepare Vectors        │
│  {id, values, metadata} │
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────┐
│  Insert into Endee      │
│  • Batch size: 100      │
│  • API: /vector/upsert  │
└──────────┬──────────────┘
           │
           ▼
        SUCCESS
  Documents indexed!
```

## Data Flow - Query Processing

```
 START: User asks question
       │
       ▼
┌─────────────────────────┐
│  Receive Query          │
│  "What is Python?"      │
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────┐
│  Embed Query            │
│  • Model: all-MiniLM    │
│  • Dimension: 384       │
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────┐
│  Search Endee           │
│  • API: /vector/search  │
│  • Metric: Cosine       │
│  • Top-K: 5             │
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────┐
│  Retrieve Results       │
│  • Relevant chunks      │
│  • Similarity scores    │
│  • Metadata             │
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────┐
│  Format Context         │
│  • Concatenate chunks   │
│  • Add sources          │
│  • Include scores       │
└──────────┬──────────────┘
           │
           ▼
      ┌────┴────┐
      │ LLM?    │
      └────┬────┘
           │
    ┌──────┴──────┐
    │             │
    ▼             ▼
  YES            NO
    │             │
    │             ▼
    │    ┌─────────────────┐
    │    │  Return Context │
    │    │  (Local Mode)   │
    │    └─────────────────┘
    │
    ▼
┌─────────────────────────┐
│  Generate Answer        │
│  • OpenAI / Anthropic   │
│  • Context-aware        │
│  • Natural language     │
└──────────┬──────────────┘
           │
           ▼
┌─────────────────────────┐
│  Display Answer         │
│  • Answer text          │
│  • Source attribution   │
│  • Relevance scores     │
└──────────┬──────────────┘
           │
           ▼
        SUCCESS
   Answer delivered!
```

## Component Interaction Diagram

```
┌────────────────────────────────────────────────────────────────────┐
│                        APPLICATION LAYER                           │
├────────────────────────────────────────────────────────────────────┤
│                                                                    │
│  ┌──────────────┐    ┌──────────────┐    ┌──────────────┐       │
│  │   main.py    │───▶│ rag_engine   │───▶│   LLM API    │       │
│  │              │    │              │    │  (Optional)  │       │
│  │ • CLI        │    │ • Query      │    │ • OpenAI     │       │
│  │ • Flow       │    │ • Context    │    │ • Anthropic  │       │
│  └──────┬───────┘    │ • Generate   │    └──────────────┘       │
│         │            └──────┬───────┘                            │
│         │                   │                                    │
│         ▼                   ▼                                    │
│  ┌────────────────────────────────────┐                         │
│  │    document_processor.py           │                         │
│  │                                    │                         │
│  │  • File Loading                    │                         │
│  │  • Text Chunking                   │                         │
│  │  • Embedding Generation            │                         │
│  │  • Metadata Management             │                         │
│  └────────────────┬───────────────────┘                         │
│                   │                                              │
└───────────────────┼──────────────────────────────────────────────┘
                    │
┌───────────────────┼──────────────────────────────────────────────┐
│                   │          STORAGE LAYER                       │
├───────────────────┼──────────────────────────────────────────────┤
│                   │                                              │
│                   ▼                                              │
│  ┌─────────────────────────────────┐                            │
│  │    vector_store.py              │                            │
│  │                                 │                            │
│  │  • Endee API Client             │                            │
│  │  • Index Operations             │                            │
│  │  • Vector CRUD                  │                            │
│  │  • Search Interface             │                            │
│  └────────────────┬────────────────┘                            │
│                   │                                              │
│                   ▼                                              │
│         ╔═════════════════╗                                     │
│         ║  Endee Server   ║                                     │
│         ║  (Port 8080)    ║                                     │
│         ╠═════════════════╣                                     │
│         ║ REST API        ║                                     │
│         ║ • /index/*      ║                                     │
│         ║ • /vector/*     ║                                     │
│         ╠═════════════════╣                                     │
│         ║ Storage         ║                                     │
│         ║ • HNSW Index    ║                                     │
│         ║ • Vectors       ║                                     │
│         ║ • Metadata      ║                                     │
│         ╚═════════════════╝                                     │
│                   │                                              │
│                   ▼                                              │
│         ┌─────────────────┐                                     │
│         │ Docker Volume   │                                     │
│         │ (Persistent)    │                                     │
│         └─────────────────┘                                     │
│                                                                  │
└──────────────────────────────────────────────────────────────────┘
```

## Endee API Integration Points

```
APPLICATION                        ENDEE SERVER
    │                                   │
    │  POST /api/v1/index/create        │
    ├──────────────────────────────────▶│
    │  {name, dimension, metric}        │
    │                                   │  Create HNSW index
    │◀──────────────────────────────────┤
    │  {status: "success"}              │
    │                                   │
    │  POST /api/v1/vector/upsert       │
    ├──────────────────────────────────▶│
    │  {vectors: [...]}                 │
    │                                   │  Insert vectors
    │◀──────────────────────────────────┤
    │  {inserted: count}                │
    │                                   │
    │  POST /api/v1/vector/search       │
    ├──────────────────────────────────▶│
    │  {vector, topK, metadata}         │
    │                                   │  Similarity search
    │◀──────────────────────────────────┤
    │  {matches: [...]}                 │
    │                                   │
    │  GET /api/v1/index/info/:name     │
    ├──────────────────────────────────▶│
    │                                   │  Get index info
    │◀──────────────────────────────────┤
    │  {dimension, metric, count}       │
    │                                   │
    │  GET /api/v1/index/list           │
    ├──────────────────────────────────▶│
    │                                   │  List all indexes
    │◀──────────────────────────────────┤
    │  {indexes: [...]}                 │
    │                                   │
```

## Vector Search Process

```
Query: "What is Python?"
    │
    ▼
┌───────────────────────────────┐
│  Embedding Model               │
│  (sentence-transformers)       │
│                                │
│  Input:  "What is Python?"     │
│  Output: [0.123, -0.456, ...]  │
│          (384 dimensions)      │
└────────────┬──────────────────┘
             │
             ▼
      Query Vector (384D)
      [0.123, -0.456, ...]
             │
             ▼
┌─────────────────────────────────────┐
│   ENDEE VECTOR DATABASE              │
│   ┌─────────────────────────────┐   │
│   │  HNSW Index                 │   │
│   │                             │   │
│   │  doc1: [0.124, -0.450, ...] │   │ ← Similarity: 0.95
│   │  doc2: [0.890, -0.123, ...] │   │ ← Similarity: 0.45
│   │  doc3: [0.120, -0.460, ...] │   │ ← Similarity: 0.92
│   │  doc4: [0.234, -0.567, ...] │   │ ← Similarity: 0.78
│   │  ...                        │   │
│   └─────────────────────────────┘   │
│                                     │
│   Cosine Similarity Calculation     │
│   Find Top-K most similar           │
└──────────────┬──────────────────────┘
               │
               ▼
         Results (Top-5)
    ┌──────────────────────┐
    │ 1. doc1 (0.95)       │
    │ 2. doc3 (0.92)       │
    │ 3. doc4 (0.78)       │
    │ 4. doc7 (0.71)       │
    │ 5. doc9 (0.68)       │
    └──────────────────────┘
               │
               ▼
      Extract Metadata
    ┌────────────────────────────────┐
    │ • Text chunks                  │
    │ • Source files                 │
    │ • Relevance scores             │
    │ • Chunk IDs                    │
    └────────────────────────────────┘
               │
               ▼
        Format Context
      Return to RAG Engine
```

## Deployment Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      HOST MACHINE                           │
│  ┌───────────────────────────────────────────────────────┐  │
│  │                  DOCKER ENVIRONMENT                    │  │
│  │                                                        │  │
│  │  ┌──────────────────────────────────────────────┐    │  │
│  │  │  Endee Container                             │    │  │
│  │  │  Image: endeeio/endee-server:latest          │    │  │
│  │  │  ┌────────────────────────────────────────┐  │    │  │
│  │  │  │  Endee Application                     │  │    │  │
│  │  │  │  • RESTful API Server                  │  │    │  │
│  │  │  │  • HNSW Index Engine                   │  │    │  │
│  │  │  │  • Vector Storage                      │  │    │  │
│  │  │  │  • Port: 8080                          │  │    │  │
│  │  │  └────────────────────────────────────────┘  │    │  │
│  │  │                  │                           │    │  │
│  │  │                  ▼                           │    │  │
│  │  │  ┌────────────────────────────────────────┐  │    │  │
│  │  │  │  Docker Volume: endee-data             │  │    │  │
│  │  │  │  Path: /data                           │  │    │  │
│  │  │  │  • Persistent storage                  │  │    │  │
│  │  │  │  • Indexes                             │  │    │  │
│  │  │  │  • Metadata                            │  │    │  │
│  │  │  └────────────────────────────────────────┘  │    │  │
│  │  └──────────────────┬───────────────────────────┘    │  │
│  │                     │                                │  │
│  │              Port Mapping                            │  │
│  │              8080:8080                               │  │
│  └────────────────────┼────────────────────────────────┘  │
│                       │                                   │
│              ┌────────┴────────┐                          │
│              │  localhost:8080 │                          │
│              └────────┬────────┘                          │
│                       │                                   │
│  ┌────────────────────┼────────────────────────────────┐  │
│  │           Python Application                        │  │
│  │                    │                                │  │
│  │  ┌─────────────────▼──────────────────┐            │  │
│  │  │  RAG System                         │            │  │
│  │  │  • main.py                          │            │  │
│  │  │  • document_processor.py            │            │  │
│  │  │  • vector_store.py                  │            │  │
│  │  │  • rag_engine.py                    │            │  │
│  │  └─────────────────────────────────────┘            │  │
│  └─────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

---

**Note**: These diagrams illustrate the complete system architecture, data flows,
and component interactions of the RAG system using Endee vector database.
