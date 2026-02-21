import sys
from pathlib import Path

# Add backend directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import telemetry and workflow
from backend.src.api.telemetry import setup_telemetry
from backend.src.graph.workflow import app as compliance_graph

# Setup telemetry
setup_telemetry()

# Create FastAPI app
app = FastAPI(
    title="Compliance QA Pipeline",
    description="AI-powered system for auditing video content against brand compliance rules.",
    version="1.0.0",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Health check endpoint
@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "service": "Compliance QA Pipeline API"
    }

# Include routes from backend
@app.post("/audit")
async def audit_video(request: dict):
    """Audit a video for compliance violations"""
    try:
        video_url = request.get("video_url")
        if not video_url:
            return {"error": "video_url is required"}
        
        # Run the compliance graph
        result = compliance_graph.invoke({
            "video_url": video_url,
            "transcription": "",
            "ocr_text": "",
            "violations": []
        })
        
        return result
    except Exception as e:
        return {"error": str(e)}

@app.get("/")
async def root():
    return {
        "service": "Compliance QA Pipeline",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }
