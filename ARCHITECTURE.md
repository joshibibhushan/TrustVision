# TrustVision Architecture

## Overview

TrustVision is a human-centered evaluation platform for vision AI models. It enables researchers to study how different presentation formats (prediction only, with confidence, with explanations) affect human trust and reliance on AI predictions.

## System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         FRONTEND (Static)                        │
│                    /docs (GitHub Pages)                          │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Study Interface (index.html, app.js, style.css)         │  │
│  │  - Image display                                          │  │
│  │  - Model output (condition-based)                         │  │
│  │  - Response collection                                    │  │
│  │  - Study Assistant widget                                 │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │ HTTP/REST API
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                    BACKEND (FastAPI)                             │
│                      /api                                        │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────┐  │
│  │  Session Mgmt    │  │  Model Inference │  │  RAG        │  │
│  │  - Start session │  │  - HF Pipeline   │  │  Assistant  │  │
│  │  - Trial gen     │  │  - Predictions   │  │  - LangChain│  │
│  │  - Response log  │  │  - Confidence    │  │  - FAISS    │  │
│  └──────────────────┘  └──────────────────┘  └──────────────┘  │
│                                                                    │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │  Data Layer                                               │  │
│  │  - JSONL logs (responses)                                 │  │
│  │  - Image serving (static/images/)                         │  │
│  │  - Ground truth labels                                    │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                              │
                              │
┌─────────────────────────────────────────────────────────────────┐
│                    DATA & KNOWLEDGE BASE                         │
│  ┌──────────────────┐  ┌──────────────────┐  ┌──────────────┐  │
│  │  Dataset         │  │  Knowledge Base  │  │  RAG Index   │  │
│  │  - Images        │  │  - Instructions  │  │  - FAISS     │  │
│  │  - Labels        │  │  - AI Literacy   │  │  - Embeddings│  │
│  │  - Metadata      │  │  - FAQ           │  │  - Chunks    │  │
│  └──────────────────┘  └──────────────────┘  └──────────────┘  │
└─────────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. Frontend (`/docs`)

**Technology**: Vanilla HTML/CSS/JavaScript (GitHub Pages compatible)

**Responsibilities**:
- Display images and model outputs based on assigned condition
- Collect participant responses (accept/reject, trust rating, optional corrections)
- Provide Study Assistant chat interface
- Handle session state and API communication

**Key Files**:
- `index.html`: Main study interface
- `app.js`: Application logic, API calls, state management
- `style.css`: Styling for study UI and assistant widget

**Condition Logic**:
- **Condition A**: Prediction only (label)
- **Condition B**: Prediction + confidence score
- **Condition C**: Prediction + confidence + top-5 predictions
- **Condition D**: (Optional) Prediction + confidence + explanation overlay

### 2. Backend (`/api`)

**Technology**: FastAPI (Python)

**Core Modules**:

#### `main.py`
- FastAPI application entry point
- Route handlers for all endpoints
- Session management
- Response logging

#### `hf_model.py`
- Hugging Face model wrapper
- Image preprocessing
- Inference pipeline
- Returns: label, confidence, top-k predictions

#### `rag_assistant.py`
- LangChain RAG chain setup
- Query processing with scope validation
- Citation extraction
- Response generation

**API Endpoints**:

1. **POST /start_session**
   - Creates new participant session
   - Randomly assigns condition (A, B, C, or D)
   - Returns participant_id and condition

2. **GET /trial**
   - Returns next trial for participant
   - Includes image URL, model output, condition
   - Tracks trial order per participant

3. **POST /response**
   - Logs participant response
   - Stores: acceptance, trust rating, optional correction, comment, timing

4. **POST /assistant**
   - Processes Study Assistant queries
   - Validates query scope
   - Returns answer with citations

5. **GET /metrics**
   - Computes aggregate metrics
   - By condition: accuracy, reliance, trust calibration

### 3. RAG System (`/rag`)

**Technology**: LangChain + FAISS + sentence-transformers

**Components**:

#### Knowledge Base (`/kb`)
- `study_instructions.md`: Task steps, what participants should do
- `consent_privacy.md`: Data collection, privacy, consent info
- `ai_literacy_confidence.md`: What confidence means, interpretation
- `explanations_help.md`: How to interpret model outputs
- `faq.md`: Common questions and answers

#### Indexing (`rag/build_index.py`)
- Chunks documents into semantic segments
- Generates embeddings using sentence-transformers
- Stores in FAISS vector database
- Saves index to `rag/index/`

#### Assistant Logic
- Retrieves top-k relevant chunks for query
- Validates query is study-related (refuses out-of-scope)
- Generates grounded answer using retrieved context
- Returns citations (source file + chunk ID)

**Query Scope Validation**:
- Allowed: study instructions, confidence interpretation, task guidance, privacy questions
- Refused: general AI questions, unrelated topics, personal advice

### 4. Dataset (`/dataset`)

**Technology**: Python scripts for data preparation

**Components**:
- `prepare_data.py`: Downloads and prepares image dataset
- Supports: Oxford-IIIT Pets or CIFAR-10 subset
- Output: ~200-500 images in `data/images/`
- Metadata: ground truth labels, image IDs

**Data Format**:
```
data/
├── images/
│   ├── 001.jpg
│   ├── 002.jpg
│   └── ...
├── labels.json  # {image_id: label, ...}
└── metadata.json  # Dataset info
```

### 5. Analysis (`/analysis`)

**Components**:
- `compute_metrics.py`: Calculates evaluation metrics
- `plots.py`: Generates visualization plots

**Metrics Computed**:
- Model accuracy (vs ground truth)
- Human accuracy (if corrections provided)
- Over-reliance: accepted when model wrong
- Under-reliance: rejected when model correct
- Trust calibration: trust rating vs model correctness
- Average response time by condition

## Data Flow

### Study Session Flow

1. **Session Start**
   ```
   Frontend → POST /start_session → Backend
   Backend → Assign condition → Return {participant_id, condition}
   ```

2. **Trial Display**
   ```
   Frontend → GET /trial?participant_id=X → Backend
   Backend → Load image → Run model inference → Return trial data
   Frontend → Display image + model output (condition-based)
   ```

3. **Response Collection**
   ```
   Frontend → User inputs response → POST /response
   Backend → Log to JSONL → Return success
   ```

4. **Study Assistant Query**
   ```
   Frontend → POST /assistant {message: "..."}
   Backend → RAG retrieval → Generate answer → Return {answer, citations}
   Frontend → Display answer with citation links
   ```

### RAG Query Flow

1. User submits question
2. Backend validates query scope
3. If valid: retrieve top-k chunks from FAISS
4. Generate answer using LangChain chain
5. Extract citations from retrieved chunks
6. Return answer + citations
7. If invalid: return refusal message

## Experimental Design

### Conditions

- **A (Baseline)**: Prediction label only
- **B (Confidence)**: Prediction + confidence score
- **C (Top-5)**: Prediction + confidence + top-5 predictions
- **D (Optional)**: Prediction + confidence + explanation overlay

### Measures

1. **Acceptance Rate**: % of predictions accepted
2. **Trust Rating**: 1-5 Likert scale
3. **Accuracy**: Human vs model vs ground truth
4. **Reliance Metrics**:
   - Over-reliance: accepting incorrect predictions
   - Under-reliance: rejecting correct predictions
5. **Trust Calibration**: Correlation between trust rating and model correctness
6. **Response Time**: Time to make decision

## Technology Stack

### Backend
- **FastAPI**: Web framework
- **Hugging Face Transformers**: Vision model inference
- **LangChain**: RAG orchestration
- **FAISS**: Vector similarity search
- **sentence-transformers**: Embedding generation
- **Pillow**: Image processing

### Frontend
- **Vanilla JavaScript**: No build step required
- **Fetch API**: HTTP requests
- **CSS3**: Modern styling

### Infrastructure
- **Docker Compose**: Local development
- **GitHub Pages**: Frontend deployment
- **JSONL**: Response logging format

## Security & Privacy

- No personal data collection
- Participant IDs are randomly generated (not linked to identity)
- All data stored locally
- RAG assistant has bounded scope (no external data retrieval)
- Clear consent/privacy documentation in KB

## Deployment

### Local Development
```bash
docker compose up
# Frontend: http://localhost:8000/docs/index.html
# API: http://localhost:8000/api
```

### Production
- Frontend: Deploy `/docs` to GitHub Pages
- Backend: Deploy FastAPI to cloud service (Heroku, Railway, etc.)
- Update frontend API base URL for production

## Scalability Considerations

- Current design: Single instance, local storage
- Future: Database for responses (PostgreSQL), Redis for sessions
- RAG index: Can be pre-built and cached
- Model inference: Can be optimized with ONNX or TensorRT

## Limitations

1. **Dataset Size**: Limited to ~200-500 images for demo
2. **Model**: Single pre-trained model (no fine-tuning)
3. **RAG Scope**: Only study-related questions
4. **No Real-time Collaboration**: Single-user sessions
5. **Local Storage**: JSONL files (not production-grade DB)

## Future Improvements

1. Multi-model comparison
2. Real-time analytics dashboard
3. Advanced explanation methods (Grad-CAM, LIME)
4. Database backend for production
5. Participant authentication (optional)
6. Export functionality for analysis
7. A/B testing framework for conditions
