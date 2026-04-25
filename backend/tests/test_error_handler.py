"""Unit tests for error handler middleware."""
import pytest
from unittest.mock import Mock, AsyncMock, patch
from fastapi import Request, HTTPException, status
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError, OperationalError
from backend.middleware.error_handler import error_handler_middleware, _extract_error_context


class TestErrorHandlerMiddleware:
    """Test suite for error handler middleware."""
    
    @pytest.mark.asyncio
    async def test_successful_request_passes_through(self):
        """Test that successful requests pass through without modification."""
        # Arrange
        mock_request = Mock(spec=Request)
        mock_request.url.path = "/patients"
        mock_request.method = "GET"
        mock_request.headers = {}
        mock_request.path_params = {}
        mock_request.query_params = {}
        
        mock_response = JSONResponse(content={"status": "ok"})
        mock_call_next = AsyncMock(return_value=mock_response)
        
        # Act
        response = await error_handler_middleware(mock_request, mock_call_next)
        
        # Assert
        assert response == mock_response
        assert mock_call_next.called
    
    @pytest.mark.asyncio
    async def test_sqlalchemy_error_returns_503(self):
        """Test that SQLAlchemyError returns 503 with 'Database error occurred'."""
        # Arrange
        mock_request = Mock(spec=Request)
        mock_request.url.path = "/patients"
        mock_request.method = "POST"
        mock_request.headers = {}
        mock_request.path_params = {}
        mock_request.query_params = {}
        
        mock_call_next = AsyncMock(side_effect=OperationalError("Connection failed", None, None))
        
        # Act
        with patch('backend.middleware.error_handler.logger') as mock_logger:
            response = await error_handler_middleware(mock_request, mock_call_next)
        
        # Assert
        assert response.status_code == status.HTTP_503_SERVICE_UNAVAILABLE
        assert response.body == b'{"detail":"Database error occurred"}'
        assert mock_logger.error.called
    
    @pytest.mark.asyncio
    async def test_http_exception_returns_appropriate_status(self):
        """Test that HTTPException returns the appropriate status code and detail."""
        # Arrange
        mock_request = Mock(spec=Request)
        mock_request.url.path = "/patients/999"
        mock_request.method = "GET"
        mock_request.headers = {}
        mock_request.path_params = {"patient_id": "999"}
        mock_request.query_params = {}
        
        http_exception = HTTPException(status_code=404, detail="Patient not found")
        mock_call_next = AsyncMock(side_effect=http_exception)
        
        # Act
        with patch('backend.middleware.error_handler.logger') as mock_logger:
            response = await error_handler_middleware(mock_request, mock_call_next)
        
        # Assert
        assert response.status_code == 404
        assert response.body == b'{"detail":"Patient not found"}'
        assert mock_logger.warning.called
    
    @pytest.mark.asyncio
    async def test_generic_exception_returns_500(self):
        """Test that generic exceptions return 500 with 'Internal server error'."""
        # Arrange
        mock_request = Mock(spec=Request)
        mock_request.url.path = "/diagnose"
        mock_request.method = "POST"
        mock_request.headers = {}
        mock_request.path_params = {}
        mock_request.query_params = {}
        
        mock_call_next = AsyncMock(side_effect=ValueError("Unexpected error"))
        
        # Act
        with patch('backend.middleware.error_handler.logger') as mock_logger:
            response = await error_handler_middleware(mock_request, mock_call_next)
        
        # Assert
        assert response.status_code == status.HTTP_500_INTERNAL_SERVER_ERROR
        assert response.body == b'{"detail":"Internal server error"}'
        assert mock_logger.error.called
    
    @pytest.mark.asyncio
    async def test_error_logging_includes_request_context(self):
        """Test that error logging includes request_id, patient_id, visit_id context."""
        # Arrange
        mock_request = Mock(spec=Request)
        mock_request.url.path = "/patients/123/history"
        mock_request.method = "GET"
        mock_request.headers = {"X-Request-ID": "req-12345"}
        mock_request.path_params = {"patient_id": "123"}
        mock_request.query_params = {}
        
        mock_call_next = AsyncMock(side_effect=Exception("Test error"))
        
        # Act
        with patch('backend.middleware.error_handler.logger') as mock_logger:
            response = await error_handler_middleware(mock_request, mock_call_next)
        
        # Assert
        assert mock_logger.error.called
        call_args = mock_logger.error.call_args
        assert "extra" in call_args.kwargs
        extra = call_args.kwargs["extra"]
        assert extra["request_id"] == "req-12345"
        assert extra["patient_id"] == "123"
        assert extra["path"] == "/patients/123/history"
        assert extra["method"] == "GET"
    
    @pytest.mark.asyncio
    async def test_database_error_logging_includes_context(self):
        """Test that database error logging includes context information."""
        # Arrange
        mock_request = Mock(spec=Request)
        mock_request.url.path = "/diagnose"
        mock_request.method = "POST"
        mock_request.headers = {"X-Request-ID": "req-67890"}
        mock_request.path_params = {}
        mock_request.query_params = {"patient_id": "456"}
        
        mock_call_next = AsyncMock(side_effect=SQLAlchemyError("Database connection lost"))
        
        # Act
        with patch('backend.middleware.error_handler.logger') as mock_logger:
            response = await error_handler_middleware(mock_request, mock_call_next)
        
        # Assert
        assert mock_logger.error.called
        call_args = mock_logger.error.call_args
        assert "extra" in call_args.kwargs
        extra = call_args.kwargs["extra"]
        assert extra["request_id"] == "req-67890"
        assert extra["patient_id"] == "456"
    
    @pytest.mark.asyncio
    async def test_http_exception_logging_includes_status_code(self):
        """Test that HTTPException logging includes status code."""
        # Arrange
        mock_request = Mock(spec=Request)
        mock_request.url.path = "/patients/999"
        mock_request.method = "GET"
        mock_request.headers = {}
        mock_request.path_params = {"patient_id": "999"}
        mock_request.query_params = {}
        
        http_exception = HTTPException(status_code=404, detail="Patient not found")
        mock_call_next = AsyncMock(side_effect=http_exception)
        
        # Act
        with patch('backend.middleware.error_handler.logger') as mock_logger:
            response = await error_handler_middleware(mock_request, mock_call_next)
        
        # Assert
        assert mock_logger.warning.called
        call_args = mock_logger.warning.call_args
        assert "extra" in call_args.kwargs
        extra = call_args.kwargs["extra"]
        assert extra["status_code"] == 404


class TestExtractErrorContext:
    """Test suite for _extract_error_context helper function."""
    
    def test_extract_request_id_from_headers(self):
        """Test extracting request_id from headers."""
        # Arrange
        mock_request = Mock(spec=Request)
        mock_request.headers = {"X-Request-ID": "req-abc123"}
        mock_request.path_params = {}
        mock_request.query_params = {}
        
        # Act
        context = _extract_error_context(mock_request)
        
        # Assert
        assert context["request_id"] == "req-abc123"
    
    def test_extract_patient_id_from_path_params(self):
        """Test extracting patient_id from path parameters."""
        # Arrange
        mock_request = Mock(spec=Request)
        mock_request.headers = {}
        mock_request.path_params = {"patient_id": "123"}
        mock_request.query_params = {}
        
        # Act
        context = _extract_error_context(mock_request)
        
        # Assert
        assert context["patient_id"] == "123"
    
    def test_extract_visit_id_from_path_params(self):
        """Test extracting visit_id from path parameters."""
        # Arrange
        mock_request = Mock(spec=Request)
        mock_request.headers = {}
        mock_request.path_params = {"visit_id": "456"}
        mock_request.query_params = {}
        
        # Act
        context = _extract_error_context(mock_request)
        
        # Assert
        assert context["visit_id"] == "456"
    
    def test_extract_patient_id_from_query_params_fallback(self):
        """Test extracting patient_id from query parameters as fallback."""
        # Arrange
        mock_request = Mock(spec=Request)
        mock_request.headers = {}
        mock_request.path_params = {}
        mock_request.query_params = {"patient_id": "789"}
        
        # Act
        context = _extract_error_context(mock_request)
        
        # Assert
        assert context["patient_id"] == "789"
    
    def test_extract_visit_id_from_query_params_fallback(self):
        """Test extracting visit_id from query parameters as fallback."""
        # Arrange
        mock_request = Mock(spec=Request)
        mock_request.headers = {}
        mock_request.path_params = {}
        mock_request.query_params = {"visit_id": "101"}
        
        # Act
        context = _extract_error_context(mock_request)
        
        # Assert
        assert context["visit_id"] == "101"
    
    def test_extract_all_context_fields(self):
        """Test extracting all context fields together."""
        # Arrange
        mock_request = Mock(spec=Request)
        mock_request.headers = {"X-Request-ID": "req-full"}
        mock_request.path_params = {"patient_id": "111", "visit_id": "222"}
        mock_request.query_params = {}
        
        # Act
        context = _extract_error_context(mock_request)
        
        # Assert
        assert context["request_id"] == "req-full"
        assert context["patient_id"] == "111"
        assert context["visit_id"] == "222"
    
    def test_extract_context_with_no_fields(self):
        """Test extracting context when no fields are present."""
        # Arrange
        mock_request = Mock(spec=Request)
        mock_request.headers = {}
        mock_request.path_params = {}
        mock_request.query_params = {}
        
        # Act
        context = _extract_error_context(mock_request)
        
        # Assert
        assert context["request_id"] is None
        assert context["patient_id"] is None
        assert context["visit_id"] is None
