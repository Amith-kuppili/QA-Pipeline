"""
Unit tests for the compliance audit workflow nodes.
"""

import pytest
import logging
from unittest.mock import Mock, patch, MagicMock
from backend.src.graph.state import VideoAuditState, ComplianceIssue
from backend.src.graph.nodes import index_video_node, audit_content_node


class TestIndexerNode:
    """Tests for the video indexing node."""

    @patch('backend.src.graph.nodes.VideoIndexerService')
    def test_index_video_success(self, mock_vi_service):
        """Test successful video indexing."""
        # Mock the VideoIndexer service
        mock_instance = MagicMock()
        mock_vi_service.return_value = mock_instance
        
        # Mock methods
        mock_instance.download_youtube_video.return_value = "/path/to/video.mp4"
        mock_instance.upload_video.return_value = "azure-video-id-123"
        mock_instance.wait_for_processing.return_value = {
            "videos": [{
                "insights": {
                    "transcript": [
                        {"text": "This is a test transcript"},
                        {"text": "With multiple parts"}
                    ],
                    "ocr": [
                        {"text": "On-screen text"},
                        {"text": "More text"}
                    ]
                }
            }],
            "summarizedInsights": {
                "duration": {"seconds": 60}
            }
        }
        mock_instance.extract_data.return_value = {
            "transcript": "Test transcript",
            "ocr_text": ["OCR text"],
            "video_metadata": {"duration": 60, "platform": "youtube"}
        }
        
        # Create test state
        state: VideoAuditState = {
            "video_url": "https://youtu.be/test123",
            "video_id": "vid_test",
            "local_file_path": None,
            "video_metadata": {},
            "transcript": None,
            "ocr_text": [],
            "compliance_results": [],
            "final_status": "",
            "final_report": "",
            "errors": []
        }
        
        # Run node
        result = index_video_node(state)
        
        # Assertions
        assert "transcript" in result
        assert result["transcript"] is not None

    @patch('backend.src.graph.nodes.VideoIndexerService')
    def test_index_video_invalid_url(self, mock_vi_service):
        """Test indexing with invalid URL."""
        mock_instance = MagicMock()
        mock_vi_service.return_value = mock_instance
        mock_instance.download_youtube_video.side_effect = Exception("Invalid URL")
        
        state: VideoAuditState = {
            "video_url": "https://invalid-url.com/video",
            "video_id": "vid_test",
            "local_file_path": None,
            "video_metadata": {},
            "transcript": None,
            "ocr_text": [],
            "compliance_results": [],
            "final_status": "",
            "final_report": "",
            "errors": []
        }
        
        result = index_video_node(state)
        
        assert "errors" in result
        assert len(result["errors"]) > 0
        assert result["final_status"] == "FAIL"


class TestAuditNode:
    """Tests for the compliance audit node."""

    @patch('backend.src.graph.nodes.AzureChatOpenAI')
    @patch('backend.src.graph.nodes.AzureOpenAIEmbeddings')
    @patch('backend.src.graph.nodes.AzureSearch')
    def test_audit_content_with_violations(self, mock_search, mock_embeddings, mock_llm):
        """Test audit finding compliance violations."""
        # Mock LLM response
        mock_response = MagicMock()
        mock_response.content = '''{
            "compliance_results": [
                {
                    "category": "Misleading Claims",
                    "severity": "CRITICAL",
                    "description": "Absolute guarantee detected"
                }
            ],
            "status": "FAIL",
            "final_report": "Found 1 critical violation"
        }'''
        
        mock_llm_instance = MagicMock()
        mock_llm_instance.invoke.return_value = mock_response
        mock_llm.return_value = mock_llm_instance
        
        # Mock embeddings
        mock_embeddings_instance = MagicMock()
        mock_embeddings_instance.embed_query.return_value = [0.1, 0.2, 0.3]
        mock_embeddings.return_value = mock_embeddings_instance
        
        # Mock search
        mock_doc = MagicMock()
        mock_doc.page_content = "Rule: No absolute guarantees"
        mock_search_instance = MagicMock()
        mock_search_instance.similarity_search.return_value = [mock_doc]
        mock_search.return_value = mock_search_instance
        
        # Create test state
        state: VideoAuditState = {
            "video_url": "https://youtu.be/test",
            "video_id": "vid_test",
            "local_file_path": None,
            "video_metadata": {"duration": 60},
            "transcript": "This product offers an absolute guarantee of success",
            "ocr_text": ["Product: Magic Solution"],
            "compliance_results": [],
            "final_status": "",
            "final_report": "",
            "errors": []
        }
        
        result = audit_content_node(state)
        
        assert result["final_status"] == "FAIL"
        assert "final_report" in result

    @patch('backend.src.graph.nodes.AzureChatOpenAI')
    @patch('backend.src.graph.nodes.AzureOpenAIEmbeddings')
    @patch('backend.src.graph.nodes.AzureSearch')
    def test_audit_no_transcript(self, mock_search, mock_embeddings, mock_llm):
        """Test audit with missing transcript."""
        state: VideoAuditState = {
            "video_url": "https://youtu.be/test",
            "video_id": "vid_test",
            "local_file_path": None,
            "video_metadata": {},
            "transcript": "",  # Empty transcript
            "ocr_text": [],
            "compliance_results": [],
            "final_status": "",
            "final_report": "",
            "errors": []
        }
        
        result = audit_content_node(state)
        
        assert result["final_status"] == "FAIL"
        assert "Skipped" in result["final_report"] or "skipped" in result["final_report"].lower()


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
