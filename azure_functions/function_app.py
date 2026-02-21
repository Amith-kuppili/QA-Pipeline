"""
Azure Functions HTTP trigger for Compliance QA Pipeline.

This serverless function exposes the compliance audit workflow 
to be triggered via HTTP requests from Azure services.
"""

import azure.functions as func
import json
import logging
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv(override=True)

# Import the compliance workflow
from backend.src.graph.workflow import app as compliance_graph

# Initialize Azure Function App
app = func.FunctionApp()

# Configure logging
logger = logging.getLogger("compliance-qa-function")


@app.route(route="audit", methods=["POST"])
async def audit_video(req: func.HttpRequest) -> func.HttpResponse:
    """
    HTTP trigger function for video compliance audit.
    
    Endpoint: POST /api/audit
    
    Request body:
    {
        "video_url": "https://youtu.be/abc123",
        "session_id": "optional-session-id"
    }
    
    Response:
    {
        "session_id": "...",
        "video_id": "vid_...",
        "status": "PASS" or "FAIL",
        "compliance_results": [...],
        "final_report": "..."
    }
    """
    try:
        # Parse request body
        req_body = req.get_json()
        video_url = req_body.get("video_url")
        session_id = req_body.get("session_id", "")
        
        # Validate input
        if not video_url:
            return func.HttpResponse(
                json.dumps({"error": "Missing 'video_url' in request body"}),
                status_code=400,
                mimetype="application/json"
            )
        
        # Log request
        logger.info(f"Audit request received: {video_url} (Session: {session_id})")
        
        # Prepare graph input
        initial_inputs = {
            "video_url": video_url,
            "video_id": f"func_{session_id[:8] if session_id else 'default'}",
            "compliance_results": [],
            "errors": []
        }
        
        # Execute workflow
        final_state = compliance_graph.invoke(initial_inputs)
        
        # Format response
        response_data = {
            "session_id": session_id or "generated",
            "video_id": final_state.get("video_id"),
            "status": final_state.get("final_status", "UNKNOWN"),
            "compliance_results": final_state.get("compliance_results", []),
            "final_report": final_state.get("final_report", "No report generated.")
        }
        
        return func.HttpResponse(
            json.dumps(response_data),
            status_code=200,
            mimetype="application/json"
        )
        
    except Exception as e:
        logger.error(f"Error in audit function: {str(e)}")
        return func.HttpResponse(
            json.dumps({"error": str(e)}),
            status_code=500,
            mimetype="application/json"
        )


@app.route(route="health", methods=["GET"])
async def health_check(req: func.HttpRequest) -> func.HttpResponse:
    """Health check endpoint for monitoring."""
    return func.HttpResponse(
        json.dumps({"status": "healthy", "service": "compliance-qa-pipeline"}),
        status_code=200,
        mimetype="application/json"
    )