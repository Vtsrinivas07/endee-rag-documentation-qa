"""
RAG (Retrieval Augmented Generation) Engine
Combines retrieval from Endee with LLM generation
"""
from typing import List, Dict, Optional
from vector_store import EndeeVectorStore
import os


class RAGEngine:
    """RAG engine for question answering using Endee and LLM"""
    
    def __init__(self, vector_store: EndeeVectorStore, index_name: str, llm_provider: str = "openai"):
        """
        Initialize RAG engine
        
        Args:
            vector_store: EndeeVectorStore instance
            index_name: Name of the Endee index to query
            llm_provider: LLM provider ('openai', 'anthropic', or 'local')
        """
        self.vector_store = vector_store
        self.index_name = index_name
        self.llm_provider = llm_provider.lower()
        
        # Initialize LLM client
        self._init_llm()
    
    def _init_llm(self):
        """Initialize LLM client based on provider"""
        if self.llm_provider == "openai":
            try:
                from openai import OpenAI
                api_key = os.getenv("OPENAI_API_KEY")
                if not api_key:
                    print("⚠️  OPENAI_API_KEY not found, falling back to local mode")
                    self.llm_provider = "local"
                    return
                self.llm_client = OpenAI(api_key=api_key)
            except ImportError:
                print("⚠️  OpenAI package not installed, falling back to local mode")
                self.llm_provider = "local"
        
        elif self.llm_provider == "anthropic":
            try:
                from anthropic import Anthropic
                api_key = os.getenv("ANTHROPIC_API_KEY")
                if not api_key:
                    print("⚠️  ANTHROPIC_API_KEY not found, falling back to local mode")
                    self.llm_provider = "local"
                    return
                self.llm_client = Anthropic(api_key=api_key)
            except ImportError:
                print("⚠️  Anthropic package not installed, falling back to local mode")
                self.llm_provider = "local"
        
        # Local mode doesn't need initialization
        if self.llm_provider == "local":
            print("ℹ️  Using local mode (retrieval-only, no LLM generation)")
    
    def retrieve_context(self, query: str, top_k: int = 5) -> List[Dict]:
        """
        Retrieve relevant documents from Endee
        
        Args:
            query: User query
            top_k: Number of documents to retrieve
            
        Returns:
            List of retrieved documents with scores
        """
        results = self.vector_store.search(self.index_name, query, top_k)
        return results
    
    def format_context(self, retrieved_docs: List[Dict]) -> str:
        """
        Format retrieved documents into context string
        
        Args:
            retrieved_docs: List of retrieved documents
            
        Returns:
            Formatted context string
        """
        context_parts = []
        for i, doc in enumerate(retrieved_docs, 1):
            metadata = doc.get("metadata", {})
            text = metadata.get("text", "")
            source = metadata.get("source", "Unknown")
            score = doc.get("score", 0.0)
            
            context_parts.append(
                f"[Document {i}] (Relevance: {score:.3f})\n"
                f"Source: {source}\n"
                f"Content: {text}\n"
            )
        
        return "\n---\n".join(context_parts)
    
    def generate_answer_openai(self, query: str, context: str) -> str:
        """Generate answer using OpenAI"""
        prompt = f"""You are a helpful assistant that answers questions based on the provided context.
Use the following context to answer the question. If the answer cannot be found in the context, say so.

Context:
{context}

Question: {query}

Answer:"""
        
        try:
            response = self.llm_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful assistant that answers questions based on provided documentation."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=500
            )
            return response.choices[0].message.content
        except Exception as e:
            return f"Error generating answer with OpenAI: {e}"
    
    def generate_answer_anthropic(self, query: str, context: str) -> str:
        """Generate answer using Anthropic Claude"""
        prompt = f"""You are a helpful assistant that answers questions based on the provided context.
Use the following context to answer the question. If the answer cannot be found in the context, say so.

Context:
{context}

Question: {query}

Answer:"""
        
        try:
            response = self.llm_client.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=500,
                messages=[
                    {"role": "user", "content": prompt}
                ]
            )
            return response.content[0].text
        except Exception as e:
            return f"Error generating answer with Anthropic: {e}"
    
    def generate_answer_local(self, query: str, context: str, retrieved_docs: List[Dict]) -> str:
        """Generate answer using local retrieval only (no LLM)"""
        answer_parts = [
            "Based on the retrieved documents:\n",
            context,
            "\n" + "="*60,
            f"\nℹ️  Note: Running in local mode without LLM generation.",
            "The above are the most relevant document chunks retrieved from the vector database.",
            f"Found {len(retrieved_docs)} relevant document(s) for your query."
        ]
        return "\n".join(answer_parts)
    
    def query(self, query: str, top_k: int = 5) -> str:
        """
        Process a query using RAG
        
        Args:
            query: User query
            top_k: Number of documents to retrieve
            
        Returns:
            Generated answer
        """
        # Step 1: Retrieve relevant documents
        retrieved_docs = self.retrieve_context(query, top_k)
        
        if not retrieved_docs:
            return "❌ No relevant documents found in the database. Please make sure documents are ingested."
        
        # Step 2: Format context
        context = self.format_context(retrieved_docs)
        
        # Step 3: Generate answer based on provider
        if self.llm_provider == "openai":
            answer = self.generate_answer_openai(query, context)
        elif self.llm_provider == "anthropic":
            answer = self.generate_answer_anthropic(query, context)
        else:  # local
            answer = self.generate_answer_local(query, context, retrieved_docs)
        
        return answer
