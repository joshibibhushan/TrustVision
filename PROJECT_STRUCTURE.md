# TrustVision Project Structure

```
trustvision/
│
├── docs/                          # Frontend (GitHub Pages)
│   ├── index.html                # Main study interface
│   ├── app.js                    # Frontend logic & API calls
│   └── style.css                 # Styling
│
├── api/                           # FastAPI Backend
│   ├── main.py                   # FastAPI app & endpoints
│   ├── hf_model.py              # Hugging Face model wrapper
│   ├── rag_assistant.py         # RAG Study Assistant
│   ├── requirements.txt          # Python dependencies
│   └── Dockerfile                # Docker image definition
│
├── dataset/                       # Dataset Preparation
│   ├── prepare_data.py           # Download & prepare images
│   └── README.md                 # Dataset documentation
│
├── kb/                            # Knowledge Base (for RAG)
│   ├── study_instructions.md     # Task instructions
│   ├── consent_privacy.md        # Privacy & consent info
│   ├── ai_literacy_confidence.md # Confidence explanation
│   ├── explanations_help.md      # Explanation guide
│   └── faq.md                    # Frequently asked questions
│
├── rag/                           # RAG System
│   ├── build_index.py            # Build FAISS index
│   ├── index/                    # Generated FAISS index
│   │   ├── index.faiss          # Vector index
│   │   └── index.pkl            # Metadata
│   └── README.md                 # RAG documentation
│
├── analysis/                      # Metrics & Analysis
│   ├── compute_metrics.py        # Calculate metrics
│   ├── plots.py                  # Generate visualizations
│   ├── requirements.txt          # Analysis dependencies
│   └── README.md                 # Analysis documentation
│
├── data/                          # Data Storage
│   ├── images/                   # Dataset images
│   │   └── *.jpg                 # Image files
│   ├── logs/                     # Response logs
│   │   └── responses.jsonl      # Participant responses
│   ├── labels.json               # Ground truth labels
│   ├── metadata.json             # Dataset metadata
│   └── metrics.json              # Computed metrics
│
├── docker-compose.yml             # Docker Compose config
├── .gitignore                    # Git ignore rules
├── ARCHITECTURE.md               # Detailed architecture doc
├── README.md                     # Project overview
├── SETUP.md                      # Setup instructions
└── PROJECT_STRUCTURE.md          # This file
```

## Key Files Explained

### Frontend (`docs/`)
- **index.html**: Main study interface with image display, response forms, and Study Assistant widget
- **app.js**: Handles API communication, state management, and UI interactions
- **style.css**: Modern, responsive styling for the study interface

### Backend (`api/`)
- **main.py**: FastAPI application with endpoints for sessions, trials, responses, and assistant
- **hf_model.py**: Wraps Hugging Face vision model for inference
- **rag_assistant.py**: RAG system for Study Assistant with scope validation

### Knowledge Base (`kb/`)
- Markdown files containing study documentation
- Used by RAG system to answer participant questions
- Covers: instructions, privacy, confidence, explanations, FAQ

### RAG System (`rag/`)
- **build_index.py**: Chunks KB documents, generates embeddings, creates FAISS index
- **index/**: Generated vector database (not in git)

### Dataset (`dataset/`)
- **prepare_data.py**: Downloads/prepares image dataset
- Creates images, labels.json, and metadata.json

### Analysis (`analysis/`)
- **compute_metrics.py**: Computes metrics from responses
- **plots.py**: Generates visualization plots

## Data Flow

1. **Dataset Preparation**: `dataset/prepare_data.py` → `data/images/` + `data/labels.json`
2. **RAG Indexing**: `rag/build_index.py` → `rag/index/`
3. **Study Session**: Frontend → API → Model → Response logging
4. **Analysis**: `data/logs/responses.jsonl` → `analysis/compute_metrics.py` → `data/metrics.json`

## Environment Setup

### Development
- Backend: `uvicorn api.main:app --reload`
- Frontend: Serve `docs/` via HTTP server or FastAPI static files

### Production
- Frontend: Deploy `docs/` to GitHub Pages
- Backend: Deploy FastAPI to cloud service
- Update `API_BASE_URL` in `docs/app.js` for production

## Dependencies

### Backend (`api/requirements.txt`)
- FastAPI, Uvicorn
- Transformers, Torch
- LangChain, FAISS, sentence-transformers

### Analysis (`analysis/requirements.txt`)
- Pandas, Matplotlib, Seaborn

## Notes

- `data/` and `rag/index/` are not in git (see `.gitignore`)
- Placeholder dataset implementation in `prepare_data.py` (needs actual download logic)
- RAG assistant uses simple retrieval (can be enhanced with local LLM)
- Metrics computation is basic (can be extended with more sophisticated analysis)
