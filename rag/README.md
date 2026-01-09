# RAG System

This directory contains the RAG (Retrieval-Augmented Generation) system for the Study Assistant.

## Building the Index

```bash
python build_index.py
```

This will:
1. Load documents from `../kb/`
2. Chunk documents into semantic segments
3. Generate embeddings using sentence-transformers
4. Store in FAISS vector database
5. Save index to `index/` directory

## Index Structure

```
rag/
├── build_index.py
└── index/
    ├── index.faiss      # FAISS vector index
    ├── index.pkl        # Metadata (chunk IDs, sources)
    └── embeddings.npy   # Embedding vectors (optional)
```

## Knowledge Base

The knowledge base documents are in `../kb/`:
- `study_instructions.md`: Task steps and instructions
- `consent_privacy.md`: Privacy and consent information
- `ai_literacy_confidence.md`: What confidence means
- `explanations_help.md`: How to interpret model outputs
- `faq.md`: Common questions and answers

## Usage in Backend

The RAG system is used by `api/rag_assistant.py` to:
1. Retrieve relevant chunks for user queries
2. Generate grounded answers
3. Extract citations
4. Validate query scope
