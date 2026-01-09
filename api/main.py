"""
FastAPI backend for TrustVision study.
Handles session management, trial generation, response logging, and RAG assistant.
"""
from fastapi import FastAPI, HTTPException, Query, APIRouter
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional, List, Dict
import json
import os
import uuid
import random
from pathlib import Path

from hf_model import VisionModel
from rag_assistant import RAGAssistant

app = FastAPI(title="TrustVision API", version="1.0.0")

# Create API router with /api prefix
api_router = APIRouter(prefix="/api")

# CORS middleware for frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files (images, frontend)
static_path = Path(__file__).parent.parent / "data" / "images"
if static_path.exists():
    app.mount("/static", StaticFiles(directory=str(static_path)), name="static")

# Initialize components
model = VisionModel()
assistant = RAGAssistant()

# Session storage (in production, use a database)
sessions: Dict[str, dict] = {}
trials_data: Dict[str, List[dict]] = {}

# Load dataset metadata
DATA_DIR = Path(__file__).parent.parent / "data"
LABELS_FILE = DATA_DIR / "labels.json"
METADATA_FILE = DATA_DIR / "metadata.json"

def load_labels():
    """Load available labels from metadata."""
    if METADATA_FILE.exists():
        with open(METADATA_FILE, 'r') as f:
            metadata = json.load(f)
            return metadata.get('labels', [])
    return []

def load_trials():
    """Load trial data (images and ground truth)."""
    if not LABELS_FILE.exists():
        return []
    
    with open(LABELS_FILE, 'r') as f:
        labels = json.load(f)
    
    trials = []
    images_dir = DATA_DIR / "images"
    for image_id, label in labels.items():
        image_path = images_dir / f"{image_id}.jpg"
        if image_path.exists():
            trials.append({
                "image_id": image_id,
                "image_url": f"/static/{image_id}.jpg",
                "ground_truth": label
            })
    
    return trials

# Load data at startup
all_trials = load_trials()
available_labels = load_labels()

# Request/Response Models
class StartSessionResponse(BaseModel):
    participant_id: str
    condition: str

class TrialResponse(BaseModel):
    trial_id: str
    image_url: str
    model_output: dict
    condition: str

class ParticipantResponse(BaseModel):
    participant_id: str
    trial_id: str
    accepted: bool
    trust_rating: int
    user_label: Optional[str] = None
    comment: Optional[str] = None
    response_time_ms: int

class AssistantRequest(BaseModel):
    participant_id: str
    message: str

class AssistantResponse(BaseModel):
    answer: str
    citations: List[dict]

# Endpoints

@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "ok"}

@api_router.post("/start_session", response_model=StartSessionResponse)
def start_session():
    """
    Start a new participant session.
    Randomly assigns a condition (A, B, C, or D).
    """
    participant_id = str(uuid.uuid4())
    condition = random.choice(['A', 'B', 'C', 'D'])
    
    sessions[participant_id] = {
        "condition": condition,
        "trial_index": 0,
        "responses": []
    }
    trials_data[participant_id] = []
    
    return StartSessionResponse(
        participant_id=participant_id,
        condition=condition
    )

@api_router.get("/trial", response_model=TrialResponse)
def get_trial(participant_id: str = Query(...)):
    """
    Get the next trial for a participant.
    Returns image URL, model output, and condition.
    """
    if participant_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    session = sessions[participant_id]
    trial_index = session["trial_index"]
    
    if trial_index >= len(all_trials):
        raise HTTPException(status_code=404, detail="No more trials")
    
    trial_data = all_trials[trial_index]
    condition = session["condition"]
    
    # Run model inference
    image_path = DATA_DIR / "images" / f"{trial_data['image_id']}.jpg"
    model_output = model.predict(str(image_path))
    
    # Create trial response
    trial_id = f"{participant_id}_{trial_index}"
    trial_response = {
        "trial_id": trial_id,
        "image_url": trial_data["image_url"],
        "model_output": model_output,
        "condition": condition
    }
    
    # Store trial data
    trials_data[participant_id].append({
        "trial_id": trial_id,
        "image_id": trial_data["image_id"],
        "ground_truth": trial_data["ground_truth"],
        "model_output": model_output
    })
    
    # Increment trial index
    session["trial_index"] += 1
    
    return TrialResponse(**trial_response)

@api_router.post("/response")
def submit_response(response: ParticipantResponse):
    """
    Submit a participant response for a trial.
    Logs the response to JSONL file.
    """
    if response.participant_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    # Log response
    log_file = DATA_DIR / "logs" / "responses.jsonl"
    log_file.parent.mkdir(parents=True, exist_ok=True)
    
    log_entry = {
        "participant_id": response.participant_id,
        "trial_id": response.trial_id,
        "accepted": response.accepted,
        "trust_rating": response.trust_rating,
        "user_label": response.user_label,
        "comment": response.comment,
        "response_time_ms": response.response_time_ms,
        "timestamp": str(uuid.uuid4())  # Simple timestamp
    }
    
    with open(log_file, 'a') as f:
        f.write(json.dumps(log_entry) + '\n')
    
    # Store in session
    sessions[response.participant_id]["responses"].append(log_entry)
    
    return {"ok": True}

@api_router.post("/assistant", response_model=AssistantResponse)
def query_assistant(request: AssistantRequest):
    """
    Query the Study Assistant (RAG system).
    Returns answer with citations.
    """
    if request.participant_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    
    answer, citations = assistant.query(request.message)
    
    return AssistantResponse(
        answer=answer,
        citations=citations
    )

@api_router.get("/labels")
def get_labels():
    """Get available labels for the user label dropdown."""
    return {"labels": available_labels}

@api_router.get("/metrics")
def get_metrics():
    """
    Compute and return metrics aggregated by condition.
    """
    # Load all responses
    log_file = DATA_DIR / "logs" / "responses.jsonl"
    if not log_file.exists():
        return {"error": "No responses logged yet"}
    
    responses = []
    with open(log_file, 'r') as f:
        for line in f:
            responses.append(json.loads(line))
    
    # Group by condition and compute metrics
    # This is a simplified version - full implementation in analysis/compute_metrics.py
    metrics = {
        "total_responses": len(responses),
        "by_condition": {}
    }
    
    # TODO: Implement full metrics computation
    # For now, return basic stats
    
    return metrics

# Include the API router
app.include_router(api_router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
