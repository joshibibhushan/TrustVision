"""
Build FAISS index for RAG Study Assistant.
Chunks knowledge base documents and creates embeddings.
"""
import os
from pathlib import Path
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document

def load_kb_documents(kb_dir: Path) -> list:
    """
    Load all markdown files from knowledge base directory.
    
    Args:
        kb_dir: Path to knowledge base directory
        
    Returns:
        List of Document objects
    """
    documents = []
    
    for md_file in kb_dir.glob("*.md"):
        print(f"Loading {md_file.name}...")
        with open(md_file, 'r', encoding='utf-8') as f:
            content = f.read()
            
            # Create document with metadata
            doc = Document(
                page_content=content,
                metadata={
                    "source": f"kb/{md_file.name}",
                    "filename": md_file.name
                }
            )
            documents.append(doc)
    
    return documents

def build_index(kb_dir: Path = None, index_dir: Path = None):
    """
    Build FAISS index from knowledge base documents.
    
    Args:
        kb_dir: Path to knowledge base directory
        index_dir: Path to save index
    """
    if kb_dir is None:
        kb_dir = Path(__file__).parent.parent / "kb"
    if index_dir is None:
        index_dir = Path(__file__).parent / "index"
    
    print("Building RAG index...")
    print(f"Knowledge base: {kb_dir}")
    print(f"Index directory: {index_dir}")
    
    # Load documents
    documents = load_kb_documents(kb_dir)
    print(f"Loaded {len(documents)} documents")
    
    if not documents:
        print("Error: No documents found in knowledge base!")
        return
    
    # Split documents into chunks
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        length_function=len,
    )
    
    print("Chunking documents...")
    chunks = text_splitter.split_documents(documents)
    print(f"Created {len(chunks)} chunks")
    
    # Add chunk IDs to metadata
    for i, chunk in enumerate(chunks):
        chunk.metadata["chunk_id"] = f"chunk_{i}"
    
    # Initialize embeddings
    print("Initializing embeddings model...")
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )
    
    # Create FAISS vector store
    print("Creating FAISS index...")
    vectorstore = FAISS.from_documents(chunks, embeddings)
    
    # Save index
    index_dir.mkdir(parents=True, exist_ok=True)
    print(f"Saving index to {index_dir}...")
    vectorstore.save_local(str(index_dir))
    
    print("Index built successfully!")
    print(f"Index saved to: {index_dir}")
    print(f"Total chunks indexed: {len(chunks)}")

if __name__ == "__main__":
    build_index()
