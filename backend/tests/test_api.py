"""
Integration tests for the FastAPI server endpoints.
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, MagicMock
from backend.src.api.server import app


@pytest.fixture
def client():
    """Create a test client for the FastAPI app."""
    return TestClient(app)


class TestAuditEndpoint:
    """Tests for the /audit endpoint."""

    @patch('backend.src.api.server.compliance_graph')
    def test_audit_success(self, mock_graph, client):
        """Test successful audit request."""
        # Mock the workflow graph
        mock_graph.invoke.return_value = {
            "video_url": "https://youtu.be/test",
            "video_id": "vid_test",
            "final_status": "PASS",
            "final_report": "No violations found",
            "compliance_results": []
        }
        
        response = client.post(
            "/audit",
            json={"video_url": "https://youtu.be/dT7S75eYhcQ"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert "session_id" in data
        assert data["status"] == "PASS"
        assert "final_report" in data

    @patch('backend.src.api.server.compliance_graph')
    def test_audit_with_violations(self, mock_graph, client):
        """Test audit finding violations."""
        mock_graph.invoke.return_value = {
            "video_url": "https://youtu.be/test",
            "video_id": "vid_test",
            "final_status": "FAIL",
            "final_report": "Found compliance violations",
            "compliance_results": [
                {
                    "category": "Misleading Claims",
                    "severity": "CRITICAL",
                    "description": "Absolute guarantee detected",
                    "timestamp": "00:15:30"
                }
            ]
        }
        
        response = client.post(
            "/audit",
            json={"video_url": "https://youtu.be/test123"}
        )
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "FAIL"
        assert len(data["compliance_results"]) > 0
        assert data["compliance_results"][0]["severity"] == "CRITICAL"

    def test_audit_missing_video_url(self, client):
        """Test audit with missing video_url."""
        response = client.post(
            "/audit",
            json={}
        )
        
        assert response.status_code == 422  # Validation error

    @patch('backend.src.api.server.compliance_graph')
    def test_audit_workflow_error(self, mock_graph, client):
        """Test audit when workflow fails."""
        mock_graph.invoke.side_effect = Exception("Workflow error")
        
        response = client.post(
            "/audit",
            json={"video_url": "https://youtu.be/test"}
        )
        
        assert response.status_code == 500


class TestHealthEndpoint:
    """Tests for the /health endpoint."""

    def test_health_check(self, client):
        """Test health check endpoint."""
        response = client.get("/health")
        
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"


class TestDocsEndpoint:
    """Tests for API documentation."""

    def test_swagger_docs_available(self, client):
        """Test Swagger UI is available."""
        response = client.get("/docs")
        
        assert response.status_code == 200
        assert "swagger" in response.text.lower()

    def test_openapi_schema_available(self, client):
        """Test OpenAPI schema is available."""
        response = client.get("/openapi.json")
        
        assert response.status_code == 200
        data = response.json()
        assert "paths" in data
        assert "/audit" in data["paths"]


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
