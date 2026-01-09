# TrustVision

A human-centered evaluation platform for vision AI models that studies how different presentation formats affect human trust and reliance on AI predictions.

## Motivation

As AI vision systems become more prevalent, understanding how humans interact with and trust these systems is crucial. TrustVision enables researchers to:

- Evaluate how different information presentations (prediction only, with confidence, with explanations) affect human decision-making
- Measure over-reliance (trusting incorrect predictions) and under-reliance (rejecting correct predictions)
- Study trust calibration (alignment between trust ratings and model correctness)
- Provide a Study Assistant powered by RAG to help participants understand the task

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    FRONTEND (Static)                         │
│              /docs (GitHub Pages)                            │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Study Interface + Study Assistant Widget            │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                          │
                          │ HTTP/REST
                          ▼
┌─────────────────────────────────────────────────────────────┐
│                    BACKEND (FastAPI)                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │  Session     │  │  Model       │  │  RAG Assistant   │  │
│  │  Management  │  │  Inference   │  │  (LangChain)     │  │
│  └──────────────┘  └──────────────┘  └──────────────────┘  │
└─────────────────────────────────────────────────────────────┘
                          │
                          ▼
┌─────────────────────────────────────────────────────────────┐
│              DATA & KNOWLEDGE BASE                           │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐  │
│  │  Dataset     │  │  Knowledge   │  │  RAG Index       │  │
│  │  (Images)    │  │  Base (KB)   │  │  (FAISS)         │  │
│  └──────────────┘  └──────────────┘  └──────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

See [ARCHITECTURE.md](ARCHITECTURE.md) for detailed architecture documentation.

## Experimental Conditions

The study compares four presentation formats:

- **Condition A (Baseline)**: Prediction label only
- **Condition B (Confidence)**: Prediction + confidence score
- **Condition C (Top-5)**: Prediction + confidence + top-5 predictions
- **Condition D (Optional)**: Prediction + confidence + explanation overlay

## Measures

- **Acceptance Rate**: Percentage of predictions accepted by participants
- **Trust Rating**: 1-5 Likert scale rating of trust in the prediction
- **Accuracy**: Human accuracy vs model accuracy vs ground truth
- **Over-reliance**: Accepting incorrect predictions
- **Under-reliance**: Rejecting correct predictions
- **Trust Calibration**: Correlation between trust rating and model correctness
- **Response Time**: Time taken to make a decision

## RAG Study Assistant

The Study Assistant is a bounded RAG system that:

- Answers questions about: task instructions, confidence interpretation, explanation help, privacy/consent
- Uses a local knowledge base (no web browsing)
- Provides citations for all answers
- Refuses questions outside the study scope

**Knowledge Base Contents**:
- Study instructions and task steps
- AI literacy: what confidence means, common pitfalls
- Explanation interpretation guide
- Privacy and consent information
- FAQ

## Quick Start

### Prerequisites

- Python 3.9+
- Docker and Docker Compose (optional, for containerized setup)
- Git

### Setup

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/trustvision.git
   cd trustvision
   ```

2. **Prepare the dataset**
   ```bash
   cd dataset
   python prepare_data.py
   ```

3. **Build the RAG index**
   ```bash
   cd rag
   python build_index.py
   ```

4. **Install backend dependencies**
   ```bash
   cd api
   pip install -r requirements.txt
   ```

5. **Start the backend**
   ```bash
   cd api
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

6. **Open the frontend**
   - Open `docs/index.html` in a browser
   - Or serve via a local server: `python -m http.server 8080` in the `docs/` directory

### Docker Compose (Recommended)

```bash
docker compose up
```

This will:
- Start the FastAPI backend on `http://localhost:8000`
- Serve the frontend (accessible via backend static files or separately)

## GitHub Pages Deployment

1. **Configure GitHub Pages**
   - Go to repository Settings → Pages
   - Set source to `/docs` directory
   - Save

2. **Update API base URL**
   - Edit `docs/app.js`
   - Update `API_BASE_URL` to your production backend URL

3. **Deploy**
   - Push changes to main branch
   - GitHub Pages will automatically deploy `/docs`

## API Endpoints

### POST /start_session
Start a new participant session. Returns participant_id and assigned condition.

### GET /trial?participant_id={id}
Get the next trial for a participant. Returns image URL, model output, and condition.

### POST /response
Submit a participant response (acceptance, trust rating, optional correction, comment).

### POST /assistant
Query the Study Assistant. Returns answer with citations.

### GET /metrics
Get computed metrics aggregated by condition.

## Analysis

After collecting responses, compute metrics:

```bash
cd analysis
python compute_metrics.py
python plots.py
```

## Project Structure

```
trustvision/
├── docs/                    # Frontend (GitHub Pages)
│   ├── index.html
│   ├── app.js
│   └── style.css
├── api/                     # FastAPI backend
│   ├── main.py
│   ├── hf_model.py
│   ├── rag_assistant.py
│   └── requirements.txt
├── dataset/                 # Dataset preparation
│   ├── prepare_data.py
│   └── README.md
├── kb/                      # Knowledge base for RAG
│   ├── study_instructions.md
│   ├── consent_privacy.md
│   ├── ai_literacy_confidence.md
│   ├── explanations_help.md
│   └── faq.md
├── rag/                     # RAG system
│   ├── build_index.py
│   └── index/               # Generated FAISS index
├── analysis/                # Metrics and plots
│   ├── compute_metrics.py
│   └── plots.py
├── data/                    # Data storage
│   ├── images/              # Dataset images
│   └── logs/                # Response logs (JSONL)
├── docker-compose.yml
├── ARCHITECTURE.md
└── README.md
```

## Limitations

- Demo dataset limited to ~200-500 images
- Single pre-trained model (no fine-tuning)
- RAG assistant has bounded scope (study-related only)
- Local storage (JSONL files, not production database)
- Single-user sessions (no real-time collaboration)

## Future Improvements

- Multi-model comparison
- Real-time analytics dashboard
- Advanced explanation methods (Grad-CAM, LIME)
- Database backend for production
- Participant authentication (optional)
- Export functionality for analysis
- A/B testing framework for conditions

## License

[Add your license here]

## Citation

If you use TrustVision in your research, please cite:

```bibtex
@software{trustvision2024,
  title={TrustVision: Human-Centered Evaluation Platform for Vision AI},
  author={[Your Name]},
  year={2024},
  url={https://github.com/yourusername/trustvision}
}
```

## Contributing

Contributions welcome! Please open an issue or submit a pull request.

## Contact

[Your contact information]
