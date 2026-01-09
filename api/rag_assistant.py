"""
RAG-powered Study Assistant using LangChain.
Provides bounded answers about the study with citations.
"""
import os
from pathlib import Path
from typing import Tuple, List, Dict
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
import re

class RAGAssistant:
    """RAG assistant with bounded scope for study-related questions."""
    
    # Keywords that indicate study-related queries
    STUDY_KEYWORDS = [
        'study', 'task', 'instruction', 'confidence', 'prediction',
        'model', 'ai', 'trust', 'rating', 'trial', 'image',
        'explanation', 'top-5', 'privacy', 'consent', 'data',
        'participant', 'response', 'accept', 'reject', 'label'
    ]
    
    # Out-of-scope patterns
    OUT_OF_SCOPE_PATTERNS = [
        r'\b(weather|news|sports|politics|medical advice|legal)\b',
        r'\b(how to|tutorial|guide|recipe)\b.*\b(not.*study|unrelated)',
    ]
    
    def __init__(self, index_path: Path = None):
        """
        Initialize RAG assistant.
        
        Args:
            index_path: Path to FAISS index directory
        """
        if index_path is None:
            index_path = Path(__file__).parent.parent / "rag" / "index"
        
        self.index_path = index_path
        self.vectorstore = None
        self.qa_chain = None
        
        # Initialize embeddings
        self.embeddings = HuggingFaceEmbeddings(
            model_name="sentence-transformers/all-MiniLM-L6-v2"
        )
        
        # Load index if it exists
        if index_path.exists() and (index_path / "index.faiss").exists():
            self._load_index()
        else:
            print("Warning: RAG index not found. Run rag/build_index.py first.")
    
    def _load_index(self):
        """Load the FAISS vector store."""
        try:
            self.vectorstore = FAISS.load_local(
                str(self.index_path),
                self.embeddings,
                allow_dangerous_deserialization=True
            )
        except Exception as e:
            print(f"Error loading RAG index: {e}")
            self.vectorstore = None
    
    def _is_study_related(self, query: str) -> bool:
        """
        Check if query is study-related.
        
        Args:
            query: User query string
            
        Returns:
            True if query is study-related
        """
        query_lower = query.lower()
        
        # Check for out-of-scope patterns
        for pattern in self.OUT_OF_SCOPE_PATTERNS:
            if re.search(pattern, query_lower, re.IGNORECASE):
                return False
        
        # Check for study-related keywords
        keyword_count = sum(1 for keyword in self.STUDY_KEYWORDS if keyword in query_lower)
        
        # If at least one keyword matches, consider it study-related
        return keyword_count > 0
    
    def _simple_retrieval_answer(self, query: str) -> Tuple[str, List[Dict]]:
        """
        Simple retrieval-based answer (without LLM).
        Returns the most relevant chunk as answer.
        
        Args:
            query: User query
            
        Returns:
            Tuple of (answer, citations)
        """
        if not self.vectorstore:
            return "I'm sorry, the knowledge base is not available. Please contact the study administrator.", []
        
        # Retrieve relevant documents
        docs = self.vectorstore.similarity_search_with_score(query, k=3)
        
        if not docs:
            return "I couldn't find relevant information in the study documentation.", []
        
        # Use the top document as answer
        top_doc = docs[0][0]
        answer = top_doc.page_content
        
        # Extract citations
        citations = []
        if hasattr(top_doc, 'metadata') and 'source' in top_doc.metadata:
            citations.append({
                "source": top_doc.metadata['source'],
                "chunk_id": top_doc.metadata.get('chunk_id', 'unknown')
            })
        
        # Add other relevant sources
        for doc, score in docs[1:]:
            if hasattr(doc, 'metadata') and 'source' in doc.metadata:
                source = doc.metadata['source']
                if not any(c['source'] == source for c in citations):
                    citations.append({
                        "source": source,
                        "chunk_id": doc.metadata.get('chunk_id', 'unknown')
                    })
        
        return answer, citations
    
    def query(self, query: str) -> Tuple[str, List[Dict]]:
        """
        Process a user query and return answer with citations.
        
        Args:
            query: User query string
            
        Returns:
            Tuple of (answer, citations)
        """
        # Validate query scope
        if not self._is_study_related(query):
            return (
                "I can only answer questions about this study and interface. "
                "Please ask about: task instructions, what confidence means, "
                "how to interpret explanations, privacy/consent, or how to proceed.",
                []
            )
        
        # Get answer from RAG system using simple retrieval
        return self._simple_retrieval_answer(query)
