"""
Technical Documentation Q&A System using RAG
Main entry point for the application
"""
import os
import sys
from pathlib import Path
from typing import List, Optional
import argparse

from document_processor import DocumentProcessor
from vector_store import EndeeVectorStore
from rag_engine import RAGEngine


def setup_endee_connection(base_url: str = "http://localhost:8080", auth_token: Optional[str] = None):
    """Initialize connection to Endee vector database"""
    return EndeeVectorStore(base_url=base_url, auth_token=auth_token)


def ingest_documents(docs_dir: str, vector_store: EndeeVectorStore, index_name: str = "tech_docs"):
    """Process and ingest documents into Endee"""
    print(f"\n📁 Processing documents from: {docs_dir}")
    
    processor = DocumentProcessor()
    docs_path = Path(docs_dir)
    
    if not docs_path.exists():
        print(f"❌ Directory not found: {docs_dir}")
        return False
    
    # Get all markdown files
    md_files = list(docs_path.glob("**/*.md"))
    txt_files = list(docs_path.glob("**/*.txt"))
    all_files = md_files + txt_files
    
    if not all_files:
        print(f"❌ No documents found in {docs_dir}")
        return False
    
    print(f"📄 Found {len(all_files)} documents")
    
    # Process each document
    all_chunks = []
    for file_path in all_files:
        print(f"   Processing: {file_path.name}")
        chunks = processor.process_file(str(file_path))
        all_chunks.extend(chunks)
    
    print(f"✅ Created {len(all_chunks)} chunks from documents")
    
    # Create index and insert into Endee
    print(f"\n🔄 Inserting into Endee index: {index_name}")
    vector_store.create_index(index_name, dimension=384)  # Using sentence-transformers/all-MiniLM-L6-v2
    vector_store.insert_documents(index_name, all_chunks)
    
    print(f"✅ Successfully ingested {len(all_chunks)} chunks into Endee")
    return True


def query_system(vector_store: EndeeVectorStore, index_name: str = "tech_docs"):
    """Interactive query loop"""
    rag_engine = RAGEngine(vector_store, index_name)
    
    print("\n" + "="*60)
    print("🤖 Technical Documentation Q&A System")
    print("="*60)
    print("Ask questions about your documentation (type 'exit' to quit)")
    print()
    
    while True:
        try:
            query = input("❓ Question: ").strip()
            
            if not query:
                continue
                
            if query.lower() in ['exit', 'quit', 'q']:
                print("\n👋 Goodbye!")
                break
            
            print("\n🔍 Searching relevant documents...")
            answer = rag_engine.query(query, top_k=5)
            
            print(f"\n💡 Answer:\n{answer}\n")
            print("-" * 60 + "\n")
            
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}\n")


def main():
    parser = argparse.ArgumentParser(description="Technical Documentation Q&A System using Endee")
    parser.add_argument("--mode", choices=["ingest", "query", "both"], default="both",
                        help="Mode: ingest documents, query system, or both")
    parser.add_argument("--docs-dir", default="./sample_docs",
                        help="Directory containing documents to ingest")
    parser.add_argument("--index-name", default="tech_docs",
                        help="Name of the Endee index")
    parser.add_argument("--endee-url", default="http://localhost:8080",
                        help="Endee server URL")
    parser.add_argument("--auth-token", default=None,
                        help="Endee authentication token (optional)")
    
    args = parser.parse_args()
    
    print("🚀 Starting Technical Documentation Q&A System")
    print(f"📍 Endee URL: {args.endee_url}")
    print(f"📊 Index Name: {args.index_name}")
    
    # Initialize Endee connection
    try:
        vector_store = setup_endee_connection(args.endee_url, args.auth_token)
        print("✅ Connected to Endee")
    except Exception as e:
        print(f"❌ Failed to connect to Endee: {e}")
        print("💡 Make sure Endee is running (use: docker-compose up -d)")
        sys.exit(1)
    
    # Ingest documents
    if args.mode in ["ingest", "both"]:
        success = ingest_documents(args.docs_dir, vector_store, args.index_name)
        if not success and args.mode == "both":
            print("⚠️  Ingestion failed, but continuing to query mode...")
    
    # Query system
    if args.mode in ["query", "both"]:
        query_system(vector_store, args.index_name)


if __name__ == "__main__":
    main()
