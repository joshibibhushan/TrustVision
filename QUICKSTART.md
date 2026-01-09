# TrustVision Quick Start

Get TrustVision running in 5 minutes!

## Prerequisites

- Python 3.9+
- pip

## Quick Setup

```bash
# 1. Prepare dataset (creates placeholder images)
cd dataset
python prepare_data.py

# 2. Build RAG index
cd ../rag
python build_index.py

# 3. Install backend dependencies
cd ../api
pip install -r requirements.txt

# 4. Start backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000

# 5. Open frontend (in new terminal)
# Option A: Direct file
open docs/index.html

# Option B: Local server
cd docs
python -m http.server 8080
# Then open http://localhost:8080/index.html
```

## Docker Quick Start

```bash
docker compose up
```

Then open `http://localhost:8000/docs/index.html`

## Verify It Works

1. ✅ Backend health: `curl http://localhost:8000/health`
2. ✅ Frontend loads without errors
3. ✅ Click "Start Study" → see image + model prediction
4. ✅ Study Assistant responds to queries

## Next Steps

- See [SETUP.md](SETUP.md) for detailed setup
- See [ARCHITECTURE.md](ARCHITECTURE.md) for system design
- See [README.md](README.md) for project overview

## Troubleshooting

**Backend won't start?**
- Check Python version: `python --version`
- Install dependencies: `pip install -r api/requirements.txt`

**RAG index missing?**
- Run: `python rag/build_index.py`

**Frontend can't connect?**
- Check backend is running on port 8000
- Update `API_BASE_URL` in `docs/app.js` if needed
