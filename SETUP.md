# TrustVision Setup Guide

This guide walks you through setting up the TrustVision project from scratch.

## Prerequisites

- Python 3.9 or higher
- pip (Python package manager)
- Docker and Docker Compose (optional, for containerized setup)
- Git

## Step-by-Step Setup

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/trustvision.git
cd trustvision
```

### 2. Prepare the Dataset

```bash
cd dataset
python prepare_data.py --dataset oxford-iiit-pet --num-images 300
```

This will:
- Create placeholder images (for demo)
- Generate `data/labels.json` with ground truth labels
- Generate `data/metadata.json` with dataset information

**Note**: For production use, implement actual dataset download in `prepare_data.py`.

### 3. Build the RAG Index

```bash
cd ../rag
python build_index.py
```

This will:
- Load all markdown files from `kb/`
- Chunk documents into semantic segments
- Generate embeddings using sentence-transformers
- Create FAISS index in `rag/index/`

### 4. Install Backend Dependencies

```bash
cd ../api
pip install -r requirements.txt
```

**Note**: This may take a while as it downloads large model files.

### 5. Start the Backend

```bash
# From the api directory
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Or use Docker Compose:

```bash
# From project root
docker compose up
```

The API will be available at `http://localhost:8000`

### 6. Open the Frontend

You have two options:

**Option A: Direct file access**
- Open `docs/index.html` in your browser
- Note: You may need to update `API_BASE_URL` in `docs/app.js` if CORS issues occur

**Option B: Local server**
```bash
cd docs
python -m http.server 8080
# Then open http://localhost:8080/index.html
```

**Option C: Serve via FastAPI**
- The backend can serve static files from `/docs` if configured
- Access at `http://localhost:8000/docs/index.html`

### 7. Test the System

1. Open the frontend in your browser
2. Click "Start Study"
3. You should see an image with model predictions
4. Try the Study Assistant widget
5. Submit a response and proceed to next trial

## Verification Checklist

- [ ] Dataset images exist in `data/images/`
- [ ] `data/labels.json` exists
- [ ] `rag/index/index.faiss` exists
- [ ] Backend starts without errors
- [ ] Frontend loads and connects to API
- [ ] Study Assistant responds to queries

## Troubleshooting

### Backend won't start

- Check Python version: `python --version` (should be 3.9+)
- Verify dependencies: `pip list | grep fastapi`
- Check port 8000 is not in use: `netstat -an | grep 8000` (Linux/Mac) or `netstat -an | findstr 8000` (Windows)

### RAG index not found

- Run `python rag/build_index.py` again
- Check that `kb/` directory contains `.md` files
- Verify `rag/index/` directory was created

### Frontend can't connect to API

- Check API is running: `curl http://localhost:8000/health`
- Update `API_BASE_URL` in `docs/app.js`
- Check CORS settings in `api/main.py`

### Model download issues

- First run will download model files (can be several GB)
- Ensure stable internet connection
- Check disk space availability

## Production Deployment

### Frontend (GitHub Pages)

1. Push code to GitHub
2. Go to Settings → Pages
3. Set source to `/docs` directory
4. Update `API_BASE_URL` in `docs/app.js` to production API URL

### Backend (Cloud Service)

1. Deploy FastAPI to Heroku, Railway, or similar
2. Set environment variables if needed
3. Ensure data persistence (use database instead of JSONL)
4. Update frontend API URL

## Next Steps

- Implement actual dataset download in `prepare_data.py`
- Add database backend for production
- Enhance RAG assistant with local LLM
- Add more visualization options in `analysis/plots.py`
- Implement full metrics computation in `analysis/compute_metrics.py`
